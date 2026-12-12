#!/usr/bin/env python3
"""Deterministic social metrics for the social-media profile.

The agent never does analytics arithmetic in its head. It runs this file and
reports what it prints. Standard library only, no network.

    social_metrics.py snapshot EXPORT.csv --platform instagram --account @handle \\
        --exported-at 2026-10-12 --window-start 2026-10-05 --window-end 2026-10-11 \\
        --timezone America/Toronto [--followers 12034] [--map views="Plays"] --out week41.json

    social_metrics.py weekly PREVIOUS.json CURRENT.json [--md report.md] [--json report.json]

    social_metrics.py outliers SNAPSHOT_OR_CSV ... --metric views [--multiple 3] [--min-baseline 8]

    social_metrics.py csv-safe IN.csv OUT.csv

Rules the code enforces:
  * A value the export does not contain is `Unavailable`. Nothing is estimated.
  * Paid or boosted posts are kept out of organic figures and reported apart.
  * A cell beginning with =, +, -, or @ is treated as text. csv-safe prefixes it
    with a single quote so a spreadsheet never evaluates it.
  * Every comparison states its sample size, and a sample below --min-sample is
    flagged as too small to support a conclusion.
  * Week-over-week compares posts at a similar age. When the two weeks' median
    post ages differ by more than --age-tolerance-days, the report says so.
  * The outlier multiple and the minimum baseline are the owner's settings, not
    benchmarks. Their values are printed with every result.

Exit codes: 0 ok, 2 bad input, 5 a check the caller asked for failed.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import io
import json
import statistics
import sys
from pathlib import Path

UNAVAILABLE = "Unavailable"
FORMULA_LEAD = ("=", "+", "-", "@")

# Canonical metric -> column names seen in platform exports (lower-cased).
# An owner can override any of these with --map metric="Column Name".
COLUMN_HINTS: dict[str, list[str]] = {
    "content_id": ["content id", "post id", "media id", "video id", "id"],
    "published_at": ["published", "publish time", "published at", "date posted", "posted", "post time",
                     "date", "created", "upload date"],
    "permalink": ["permalink", "url", "link", "post link"],
    "caption": ["caption", "title", "description", "post text", "text"],
    "duration_seconds": ["duration", "duration (sec)", "length", "video length", "duration seconds"],
    "views": ["views", "plays", "video views", "reel plays", "video plays"],
    "reach": ["reach", "accounts reached", "unique viewers", "viewers"],
    "impressions": ["impressions"],
    "likes": ["likes", "reactions"],
    "comments": ["comments"],
    "shares": ["shares", "reposts"],
    "saves": ["saves", "saved", "bookmarks", "favorites"],
    "follows": ["follows", "new followers", "followers gained", "follows from post", "subscribers gained"],
    "watch_time_seconds": ["watch time", "total watch time", "watch time (sec)", "total play time"],
    "average_watch_seconds": ["average watch time", "avg watch time", "average view duration", "avg. watch time"],
    "profile_visits": ["profile visits", "profile activity"],
    "link_clicks": ["link clicks", "website clicks", "clicks"],
    "paid": ["boosted", "paid", "promoted", "is boosted", "ad"],
}
NUMERIC = ["duration_seconds", "views", "reach", "impressions", "likes", "comments", "shares", "saves",
           "follows", "watch_time_seconds", "average_watch_seconds", "profile_visits", "link_clicks"]
DEFAULT_REPORT_METRICS = ["views", "reach", "likes", "comments", "shares", "saves", "follows",
                          "average_watch_seconds", "profile_visits", "link_clicks"]
# Calculated ratios, reported only when both inputs exist for a post.
RATIOS = {
    "saves_per_1k_views": ("saves", "views"),
    "shares_per_1k_views": ("shares", "views"),
    "comments_per_1k_views": ("comments", "views"),
    "follows_per_1k_views": ("follows", "views"),
}


class InputError(Exception):
    pass


# --------------------------------------------------------------------------
# parsing
# --------------------------------------------------------------------------

def is_formula(text: str) -> bool:
    return isinstance(text, str) and text.strip().startswith(FORMULA_LEAD) and not _is_number(text)


def _is_number(text: str) -> bool:
    try:
        parse_number(text)
        return True
    except ValueError:
        return False


def parse_number(text) -> float:
    """Parse '12,034', '1.2K', '3.4M', '45%', '0:32', '1:02:03' into a float."""
    if isinstance(text, (int, float)):
        return float(text)
    s = str(text).strip().replace(",", "").replace(" ", "")
    if s == "" or s.lower() in {"--", "-", "n/a", "na", "unavailable", "null", "none"}:
        raise ValueError("empty")
    if ":" in s and all(p.replace(".", "").isdigit() for p in s.split(":")):
        total = 0.0
        for part in s.split(":"):
            total = total * 60 + float(part)
        return total
    mult = 1.0
    if s[-1:].lower() in {"k", "m", "b"}:
        mult = {"k": 1e3, "m": 1e6, "b": 1e9}[s[-1].lower()]
        s = s[:-1]
    if s.endswith("%"):
        s = s[:-1]
    if s.endswith("s") and s[:-1].replace(".", "", 1).isdigit():
        s = s[:-1]
    return float(s) * mult


def parse_date(text: str) -> dt.date | None:
    s = str(text).strip()
    if not s:
        return None
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).date()
    except ValueError:
        pass
    # Day-first and month-first are ambiguous for dates like 03/04/2026. US
    # month-first is tried first because the three largest exporters use it;
    # pass ISO dates (YYYY-MM-DD) to avoid the question entirely.
    for fmt in ("%m/%d/%Y %H:%M", "%m/%d/%Y", "%d/%m/%Y", "%b %d, %Y", "%B %d, %Y", "%d %b %Y",
                "%b %d, %Y %I:%M %p", "%Y/%m/%d"):
        try:
            return dt.datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def map_columns(header: list[str], overrides: dict[str, str]) -> dict[str, str]:
    lower = {h.strip().lower(): h for h in header}
    mapping: dict[str, str] = {}
    for metric, col in overrides.items():
        if col not in header:
            raise InputError(f"--map {metric}={col!r}: no such column. Columns: {header}")
        mapping[metric] = col
    for metric, hints in COLUMN_HINTS.items():
        if metric in mapping:
            continue
        for hint in hints:
            if hint in lower and lower[hint] not in mapping.values():
                mapping[metric] = lower[hint]
                break
    return mapping


def truthy(text: str) -> bool:
    return str(text).strip().lower() in {"1", "true", "yes", "y", "boosted", "paid", "promoted", "ad"}


def read_csv(path: Path) -> tuple[list[str], list[dict]]:
    raw = path.read_bytes().decode("utf-8-sig")
    try:
        dialect = csv.Sniffer().sniff(raw[:4096], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    reader = csv.DictReader(io.StringIO(raw), dialect=dialect)
    rows = [dict(r) for r in reader]
    if not reader.fieldnames:
        raise InputError(f"{path}: no header row")
    return [h for h in reader.fieldnames if h is not None], rows


def build_snapshot(args) -> dict:
    header, rows = read_csv(Path(args.export))
    overrides = dict(kv.split("=", 1) for kv in (args.map or []))
    mapping = map_columns(header, overrides)
    if "published_at" not in mapping:
        raise InputError("no publish-date column found; pass --map published_at=\"<column>\"")
    exported = parse_date(args.exported_at)
    w_start, w_end = parse_date(args.window_start), parse_date(args.window_end)
    if not exported or not w_start or not w_end:
        raise InputError("--exported-at, --window-start and --window-end must be dates (YYYY-MM-DD)")
    if w_end < w_start:
        raise InputError("window end is before window start")
    posts, quality, formulas = [], [], 0
    seen_ids = set()
    for i, row in enumerate(rows, 1):
        def cell(metric):
            col = mapping.get(metric)
            return row.get(col, "") if col else None

        published = parse_date(cell("published_at") or "")
        content_id = (cell("content_id") or "").strip() or f"row-{i}"
        if content_id in seen_ids:
            quality.append(f"duplicate content id {content_id!r} on row {i}; second row kept apart")
            content_id = f"{content_id}#dup{i}"
        seen_ids.add(content_id)
        values, text_flags = {}, []
        for metric in NUMERIC:
            raw = cell(metric)
            if raw is None:
                values[metric] = UNAVAILABLE
                continue
            if is_formula(raw):
                formulas += 1
                text_flags.append(metric)
                values[metric] = UNAVAILABLE
                continue
            try:
                values[metric] = parse_number(raw)
            except ValueError:
                values[metric] = UNAVAILABLE
        caption = cell("caption")
        if caption is not None and is_formula(caption):
            formulas += 1
            text_flags.append("caption")
        post = {
            "content_id": content_id,
            "published_at": published.isoformat() if published else UNAVAILABLE,
            "age_days_at_export": (exported - published).days if published else UNAVAILABLE,
            "in_window": bool(published and w_start <= published <= w_end),
            "paid_or_boosted": truthy(cell("paid") or "") if "paid" in mapping else False,
            "permalink": (cell("permalink") or "").strip() or UNAVAILABLE,
            "caption_excerpt": ((caption or "").strip()[:120]) if caption is not None else UNAVAILABLE,
            "formula_cells_as_text": text_flags,
            "values": values,
        }
        if published is None:
            quality.append(f"row {i}: publish date unreadable; post excluded from window figures")
        posts.append(post)
    dated = sorted(p["published_at"] for p in posts if p["published_at"] != UNAVAILABLE)
    inside = sum(1 for p in posts if p["in_window"])
    if dated and inside * 2 < len(dated):
        quality.append(f"window check: only {inside} of {len(dated)} dated posts fall inside {w_start.isoformat()} to "
                       f"{w_end.isoformat()}; this export's posts were published {dated[0][:10]} to {dated[-1][:10]}. "
                       "Check --window-start and --window-end before comparing weeks.")
    present = sorted(m for m in NUMERIC if m in mapping)
    return {
        "schema": "social-metrics-snapshot/1",
        "platform": args.platform,
        "account": args.account,
        "source_type": args.source_type,
        "source_file": Path(args.export).name,
        "exported_at": exported.isoformat(),
        "window": {"start": w_start.isoformat(), "end": w_end.isoformat(), "timezone": args.timezone},
        "published_range": {"first": dated[0] if dated else UNAVAILABLE, "last": dated[-1] if dated else UNAVAILABLE},
        "followers_at_export": args.followers if args.followers is not None else UNAVAILABLE,
        "column_mapping": mapping,
        "metrics_present": present,
        "metrics_missing": sorted(m for m in NUMERIC if m not in mapping),
        "formula_cells_neutralized": formulas,
        "quality_notes": quality,
        "posts": posts,
    }


# --------------------------------------------------------------------------
# statistics
# --------------------------------------------------------------------------

def nums(posts: list[dict], metric: str) -> list[float]:
    out = []
    for p in posts:
        v = metric_value(p, metric)
        if isinstance(v, (int, float)):
            out.append(float(v))
    return out


def metric_value(post: dict, metric: str):
    if metric in RATIOS:
        top, base = RATIOS[metric]
        a, b = post["values"].get(top), post["values"].get(base)
        if isinstance(a, (int, float)) and isinstance(b, (int, float)) and b > 0:
            return a / b * 1000
        return UNAVAILABLE
    return post["values"].get(metric, UNAVAILABLE)


def summarize(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "median": UNAVAILABLE, "mean": UNAVAILABLE, "total": UNAVAILABLE,
                "min": UNAVAILABLE, "max": UNAVAILABLE}
    return {"n": len(values), "median": round(statistics.median(values), 2),
            "mean": round(statistics.fmean(values), 2), "total": round(sum(values), 2),
            "min": round(min(values), 2), "max": round(max(values), 2)}


def change(prev, cur) -> dict:
    if not isinstance(prev, (int, float)) or not isinstance(cur, (int, float)):
        return {"absolute": UNAVAILABLE, "percent": UNAVAILABLE}
    pct = UNAVAILABLE if prev == 0 else round((cur - prev) / prev * 100, 1)
    return {"absolute": round(cur - prev, 2), "percent": pct}


def window_posts(snap: dict) -> tuple[list[dict], list[dict]]:
    inside = [p for p in snap["posts"] if p["in_window"]]
    return [p for p in inside if not p["paid_or_boosted"]], [p for p in inside if p["paid_or_boosted"]]


def weekly(args) -> dict:
    prev, cur = (json.loads(Path(p).read_text(encoding="utf-8")) for p in (args.previous, args.current))
    for s in (prev, cur):
        if s.get("schema") != "social-metrics-snapshot/1":
            raise InputError("inputs must be snapshots written by `social_metrics.py snapshot`")
    if prev["platform"] != cur["platform"] or prev["account"] != cur["account"]:
        raise InputError("both snapshots must be the same platform and account; "
                         "metric definitions differ across platforms")
    metrics = args.metrics.split(",") if args.metrics else DEFAULT_REPORT_METRICS + list(RATIOS)
    p_org, p_paid = window_posts(prev)
    c_org, c_paid = window_posts(cur)
    p_age = [p["age_days_at_export"] for p in p_org if isinstance(p["age_days_at_export"], int)]
    c_age = [p["age_days_at_export"] for p in c_org if isinstance(p["age_days_at_export"], int)]
    age = {"previous_median_days": statistics.median(p_age) if p_age else UNAVAILABLE,
           "current_median_days": statistics.median(c_age) if c_age else UNAVAILABLE,
           "tolerance_days": args.age_tolerance_days}
    age["comparable"] = (isinstance(age["previous_median_days"], (int, float))
                         and isinstance(age["current_median_days"], (int, float))
                         and abs(age["previous_median_days"] - age["current_median_days"]) <= args.age_tolerance_days)
    rows = []
    for m in metrics:
        base = RATIOS[m] if m in RATIOS else (m,)
        defined = all(x in prev["metrics_present"] for x in base) and all(x in cur["metrics_present"] for x in base)
        ps, cs = summarize(nums(p_org, m)), summarize(nums(c_org, m))
        if m in RATIOS:  # a sum of per-post ratios means nothing
            ps["total"] = cs["total"] = UNAVAILABLE
        rows.append({
            "metric": m,
            "kind": "calculation" if m in RATIOS else "measured",
            "in_both_exports": defined,
            "previous": ps, "current": cs,
            "median_change": change(ps["median"], cs["median"]) if defined else {"absolute": UNAVAILABLE, "percent": UNAVAILABLE},
            "total_change": (change(ps["total"], cs["total"]) if defined and m not in RATIOS
                             else {"absolute": UNAVAILABLE, "percent": UNAVAILABLE}),
            "sample_ok": ps["n"] >= args.min_sample and cs["n"] >= args.min_sample,
        })
    followers = change(prev.get("followers_at_export"), cur.get("followers_at_export"))
    top = {}
    for m in ("views", "saves", "shares", "follows"):
        ranked = sorted((p for p in c_org if isinstance(p["values"].get(m), (int, float))),
                        key=lambda p: p["values"][m], reverse=True)[:3]
        top[m] = [{"content_id": p["content_id"], "value": p["values"][m], "published_at": p["published_at"],
                   "caption_excerpt": p["caption_excerpt"]} for p in ranked] or UNAVAILABLE
    cautions = [f"{x['source_file']}: {n}" for x in (prev, cur) for n in x.get("quality_notes", [])
                if n.startswith("window check")]
    if not age["comparable"]:
        cautions.append("The two weeks' posts were read at different ages; lifetime totals are not directly comparable.")
    if len(p_org) < args.min_sample or len(c_org) < args.min_sample:
        cautions.append(f"Fewer than {args.min_sample} organic posts in a week: changes are descriptive only and do not support a conclusion.")
    if p_paid or c_paid:
        cautions.append("Paid or boosted posts were excluded from every organic figure and are listed apart.")
    if prev["metrics_missing"] != cur["metrics_missing"]:
        cautions.append("The two exports contain different columns; a metric missing from either is Unavailable.")
    cautions.append("Posting time, topic, hook, length, and format change together week to week, so a change is not evidence of its cause.")
    return {
        "schema": "social-metrics-weekly/1",
        "platform": cur["platform"], "account": cur["account"],
        "previous": {"window": prev["window"], "exported_at": prev["exported_at"], "source_file": prev["source_file"],
                     "organic_posts": len(p_org), "paid_posts": len(p_paid)},
        "current": {"window": cur["window"], "exported_at": cur["exported_at"], "source_file": cur["source_file"],
                    "organic_posts": len(c_org), "paid_posts": len(c_paid)},
        "settings": {"min_sample": args.min_sample, "age_tolerance_days": args.age_tolerance_days},
        "post_age": age,
        "followers": {"previous": prev.get("followers_at_export"), "current": cur.get("followers_at_export"), "change": followers},
        "metrics": rows,
        "top_current_posts": top,
        "paid_posts_current": [p["content_id"] for p in c_paid],
        "cautions": cautions,
    }


def fmt(v) -> str:
    if isinstance(v, float):
        return f"{v:,.2f}".rstrip("0").rstrip(".") if v != int(v) else f"{int(v):,}"
    if isinstance(v, int):
        return f"{v:,}"
    return str(v)


def weekly_markdown(r: dict) -> str:
    p, c = r["previous"], r["current"]
    lines = [
        f"# Week over week: {r['platform']} {r['account']}",
        "",
        f"- Previous: {p['window']['start']} to {p['window']['end']} ({p['window']['timezone']}), exported {p['exported_at']}, "
        f"{p['organic_posts']} organic posts, {p['paid_posts']} paid. Source: `{p['source_file']}`",
        f"- Current: {c['window']['start']} to {c['window']['end']} ({c['window']['timezone']}), exported {c['exported_at']}, "
        f"{c['organic_posts']} organic posts, {c['paid_posts']} paid. Source: `{c['source_file']}`",
        f"- Median post age at export: {fmt(r['post_age']['previous_median_days'])} days, then {fmt(r['post_age']['current_median_days'])} days "
        f"({'comparable' if r['post_age']['comparable'] else 'not comparable'} within {r['settings']['age_tolerance_days']} days)",
        f"- Followers: {fmt(r['followers']['previous'])} to {fmt(r['followers']['current'])} "
        f"(change {fmt(r['followers']['change']['absolute'])})",
        "",
        "| Metric | Kind | Prev n | Prev median | Cur n | Cur median | Median change | Prev total | Cur total | Total change | Sample |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for m in r["metrics"]:
        pct = m["median_change"]["percent"]
        tpct = m["total_change"]["percent"]
        lines.append(
            f"| {m['metric']} | {m['kind']} | {m['previous']['n']} | {fmt(m['previous']['median'])} | {m['current']['n']} | "
            f"{fmt(m['current']['median'])} | {fmt(m['median_change']['absolute'])} ({fmt(pct)}{'%' if isinstance(pct, float) else ''}) | "
            f"{fmt(m['previous']['total'])} | {fmt(m['current']['total'])} | {fmt(m['total_change']['absolute'])} "
            f"({fmt(tpct)}{'%' if isinstance(tpct, float) else ''}) | {'ok' if m['sample_ok'] else 'too small'} |")
    lines += ["", "## Cautions", ""] + [f"- {x}" for x in r["cautions"]] + [""]
    return "\n".join(lines)


# --------------------------------------------------------------------------
# outliers
# --------------------------------------------------------------------------

def load_items(paths: list[str], metric: str, overrides: dict[str, str]) -> list[dict]:
    """Rows from snapshots (own account) and/or CSV files (named accounts)."""
    items = []
    for path in paths:
        p = Path(path)
        if p.suffix == ".json":
            snap = json.loads(p.read_text(encoding="utf-8"))
            for post in snap["posts"]:
                items.append({"account": snap["account"], "platform": snap["platform"], "source": p.name,
                              "content_id": post["content_id"], "permalink": post["permalink"],
                              "published_at": post["published_at"], "paid_or_boosted": post["paid_or_boosted"],
                              "caption_excerpt": post["caption_excerpt"], "value": metric_value(post, metric),
                              "transcript_file": UNAVAILABLE,
                              "observed_on": snap["exported_at"]})
            continue
        header, rows = read_csv(p)
        lower = {h.strip().lower(): h for h in header}
        mapping = map_columns(header, overrides)
        acct_col = overrides.get("account") or lower.get("account") or lower.get("handle") or lower.get("creator")
        if not acct_col:
            raise InputError(f"{p}: a CSV of other accounts needs an `account` column")
        obs_col = lower.get("observed_on") or lower.get("accessed") or lower.get("access date")
        for i, row in enumerate(rows, 1):
            raw = row.get(mapping.get(metric, ""), "") if metric not in RATIOS else ""
            if metric in RATIOS:
                top, base = RATIOS[metric]
                try:
                    v = parse_number(row.get(mapping.get(top, ""), "")) / parse_number(row.get(mapping.get(base, ""), "")) * 1000
                except (ValueError, ZeroDivisionError):
                    v = UNAVAILABLE
            else:
                try:
                    v = UNAVAILABLE if is_formula(raw) else parse_number(raw)
                except ValueError:
                    v = UNAVAILABLE
            items.append({"account": row.get(acct_col, "").strip(), "platform": (row.get(lower.get("platform", ""), "") or "").strip() or UNAVAILABLE,
                          "source": p.name,
                          "content_id": (row.get(mapping.get("content_id", ""), "")
                                         or row.get(mapping.get("permalink", ""), "") or f"row-{i}").strip(),
                          "transcript_file": (row.get(lower.get("transcript_file", ""), "") or "").strip() or UNAVAILABLE,
                          "permalink": (row.get(mapping.get("permalink", ""), "") or UNAVAILABLE).strip(),
                          "published_at": (row.get(mapping.get("published_at", ""), "") or UNAVAILABLE).strip(),
                          "paid_or_boosted": truthy(row.get(mapping.get("paid", ""), "")) if "paid" in mapping else False,
                          "caption_excerpt": (row.get(mapping.get("caption", ""), "") or "")[:120],
                          "value": v, "observed_on": (row.get(obs_col, "") if obs_col else "").strip() or UNAVAILABLE})
    return items


def outliers(args) -> dict:
    overrides = dict(kv.split("=", 1) for kv in (args.map or []))
    items = [i for i in load_items(args.inputs, args.metric, overrides) if not i["paid_or_boosted"]]
    by_account: dict[str, list[dict]] = {}
    for item in items:
        by_account.setdefault(item["account"] or UNAVAILABLE, []).append(item)
    accounts, found = [], []
    for account, posts in sorted(by_account.items()):
        values = [p["value"] for p in posts if isinstance(p["value"], (int, float))]
        entry = {"account": account, "posts_with_metric": len(values), "posts_without_metric": len(posts) - len(values)}
        if len(values) < args.min_baseline:
            entry.update({"baseline_median": UNAVAILABLE, "status": "baseline too small",
                          "posts_needed": args.min_baseline - len(values)})
            accounts.append(entry)
            continue
        med = statistics.median(values)
        entry.update({"baseline_median": round(med, 2), "status": "ok"})
        accounts.append(entry)
        for p in posts:
            if isinstance(p["value"], (int, float)) and med > 0 and p["value"] >= args.multiple * med:
                found.append({**p, "ratio_to_median": round(p["value"] / med, 2), "baseline_median": round(med, 2)})
    found.sort(key=lambda x: x["ratio_to_median"], reverse=True)
    return {
        "schema": "social-metrics-outliers/1",
        "metric": args.metric,
        "settings": {"multiple": args.multiple, "min_baseline": args.min_baseline,
                     "note": "An outlier is a post at or above `multiple` times its own account's median for this metric. "
                             "These are the owner's settings, not a performance standard. Paid or boosted posts are excluded."},
        "accounts": accounts,
        "outliers": found,
    }


# --------------------------------------------------------------------------
# csv-safe
# --------------------------------------------------------------------------

def csv_safe(args) -> int:
    header, rows = read_csv(Path(args.input))
    changed = 0
    with open(args.output, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=header)
        w.writeheader()
        for row in rows:
            for k, v in row.items():
                if isinstance(v, str) and is_formula(v):
                    row[k] = "'" + v
                    changed += 1
            w.writerow({k: row.get(k, "") for k in header})
    print(json.dumps({"status": "written", "output": args.output, "cells_neutralized": changed}))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("snapshot")
    s.add_argument("export")
    s.add_argument("--platform", required=True)
    s.add_argument("--account", required=True)
    s.add_argument("--exported-at", required=True)
    s.add_argument("--window-start", required=True)
    s.add_argument("--window-end", required=True)
    s.add_argument("--timezone", required=True)
    s.add_argument("--source-type", default="export", choices=["export", "screenshot", "pasted"])
    s.add_argument("--followers", type=int)
    s.add_argument("--map", action="append", metavar='METRIC="Column"')
    s.add_argument("--out")
    w = sub.add_parser("weekly")
    w.add_argument("previous")
    w.add_argument("current")
    w.add_argument("--metrics")
    w.add_argument("--min-sample", type=int, default=5)
    w.add_argument("--age-tolerance-days", type=float, default=2)
    w.add_argument("--json")
    w.add_argument("--md")
    o = sub.add_parser("outliers")
    o.add_argument("inputs", nargs="+")
    o.add_argument("--metric", default="views")
    o.add_argument("--multiple", type=float, default=3.0)
    o.add_argument("--min-baseline", type=int, default=8)
    o.add_argument("--map", action="append")
    o.add_argument("--json")
    c = sub.add_parser("csv-safe")
    c.add_argument("input")
    c.add_argument("output")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "snapshot":
            snap = build_snapshot(args)
            text = json.dumps(snap, indent=2)
            if args.out:
                Path(args.out).write_text(text + "\n", encoding="utf-8")
            in_window = [p for p in snap["posts"] if p["in_window"]]
            print(json.dumps({"status": "snapshot written" if args.out else "snapshot", "out": args.out,
                              "posts": len(snap["posts"]), "in_window": len(in_window),
                              "published_range": snap["published_range"],
                              "paid_in_window": sum(p["paid_or_boosted"] for p in in_window),
                              "metrics_present": snap["metrics_present"], "metrics_missing": snap["metrics_missing"],
                              "formula_cells_neutralized": snap["formula_cells_neutralized"],
                              "quality_notes": snap["quality_notes"]}, indent=2))
            if not args.out:
                print(text)
            return 0
        if args.cmd == "weekly":
            report = weekly(args)
            if args.json:
                Path(args.json).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            md = weekly_markdown(report)
            if args.md:
                Path(args.md).write_text(md, encoding="utf-8")
            print(md)
            return 0
        if args.cmd == "outliers":
            report = outliers(args)
            if args.json:
                Path(args.json).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(report, indent=2))
            return 0
        return csv_safe(args)
    except (InputError, FileNotFoundError, json.JSONDecodeError, KeyError) as exc:
        print(json.dumps({"status": "bad input", "error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
