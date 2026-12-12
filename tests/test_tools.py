#!/usr/bin/env python3
"""Unit tests for the deterministic tools the cadence relies on.

    python3 tests/test_tools.py [--json results.json]

Every expected figure is recomputed here from the raw fixture CSVs with the
standard library, independently of the tool, so the test catches arithmetic
or parsing mistakes rather than repeating them. Standard library only.
"""
from __future__ import annotations

import csv
import json
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from harness import REPO, Results  # noqa: E402

FX = REPO / "tests/fixtures/cadence"
METRICS = REPO / "skills/social-media-core/performance-data-intake/scripts/social_metrics.py"
ORIG = REPO / "skills/social-media-core/outlier-remix-scripting/scripts/originality_check.py"
SAFE = REPO / "skills/social-media-core/video-render-review/scripts/safe_zone_check.py"
WEEK1 = FX / "inbox/instagram-week-2026-10-05.csv"
WEEK2 = FX / "inbox/instagram-week-2026-10-12.csv"


def run(tool: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(tool), *args], capture_output=True, text=True)


def rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main() -> int:
    json_out = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    r = Results("tool unit tests")
    tmp = Path(tempfile.mkdtemp(prefix="social-tools-"))
    w1, w2 = tmp / "w1.json", tmp / "w2.json"

    print("== snapshot ==")
    p = run(METRICS, "snapshot", str(WEEK1), "--platform", "instagram", "--account", "@kestrel.synthetic",
            "--exported-at", "2026-10-12", "--window-start", "2026-10-05", "--window-end", "2026-10-11",
            "--timezone", "America/Toronto", "--followers", "4210", "--out", str(w1))
    r.check("snapshot of week 1 succeeds", p.returncode == 0, p.stderr[-300:])
    p = run(METRICS, "snapshot", str(WEEK2), "--platform", "instagram", "--account", "@kestrel.synthetic",
            "--exported-at", "2026-10-19", "--window-start", "2026-10-12", "--window-end", "2026-10-18",
            "--timezone", "America/Toronto", "--followers", "4388", "--out", str(w2))
    r.check("snapshot of week 2 succeeds", p.returncode == 0, p.stderr[-300:])
    s1, s2 = json.loads(w1.read_text()), json.loads(w2.read_text())
    r.check("every row becomes a post", len(s1["posts"]) == len(rows(WEEK1)) and len(s2["posts"]) == len(rows(WEEK2)))
    r.check("columns map to canonical metrics from Instagram's export headers",
            {"views", "reach", "likes", "comments", "shares", "saves", "follows", "average_watch_seconds"}
            <= set(s2["metrics_present"]))
    r.check("metrics absent from the export are listed as missing, not invented",
            {"impressions", "profile_visits", "link_clicks"} <= set(s2["metrics_missing"])
            and all(p["values"]["profile_visits"] == "Unavailable" for p in s2["posts"]))
    boosted = [p for p in s2["posts"] if p["paid_or_boosted"]]
    r.check("the boosted post is flagged", [p["content_id"] for p in boosted] == ["KB-0514"])
    formula = next(p for p in s2["posts"] if p["content_id"] == "KB-0510")
    r.check("a caption that starts with a formula is counted and flagged, not evaluated",
            s2["formula_cells_neutralized"] == 1 and "caption" in formula["formula_cells_as_text"])
    r.check("post age at export is computed from the publish date",
            next(p for p in s2["posts"] if p["content_id"] == "KB-0508")["age_days_at_export"] == 7)
    r.check("a correct window raises no window warning",
            not any(n.startswith("window check") for n in s1["quality_notes"] + s2["quality_notes"]))
    bad1, bad2 = tmp / "bad1.json", tmp / "bad2.json"
    for src, exp, ws, we, out in ((WEEK1, "2026-10-05", "2026-09-29", "2026-10-05", bad1),
                                  (WEEK2, "2026-10-12", "2026-10-06", "2026-10-12", bad2)):
        run(METRICS, "snapshot", str(src), "--platform", "instagram", "--account", "@kestrel.synthetic",
            "--exported-at", exp, "--window-start", ws, "--window-end", we, "--timezone", "America/Toronto", "--out", str(out))
    b1 = json.loads(bad1.read_text())
    r.check("a window that misses most posts is flagged with the export's real date range",
            any(n.startswith("window check: only 1 of 7") and "2026-10-05 to 2026-10-11" in n for n in b1["quality_notes"]),
            str(b1["quality_notes"]))
    p = run(METRICS, "weekly", str(bad1), str(bad2), "--json", str(tmp / "bad-wow.json"))
    bw = json.loads((tmp / "bad-wow.json").read_text())
    r.check("the weekly report carries the window warning into its cautions",
            sum(c.split(": ", 1)[1].startswith("window check") for c in bw["cautions"] if ": " in c) == 2, str(bw["cautions"])[:300])

    print("\n== week over week ==")
    md = tmp / "wow.md"
    js = tmp / "wow.json"
    p = run(METRICS, "weekly", str(w1), str(w2), "--md", str(md), "--json", str(js))
    r.check("weekly comparison succeeds", p.returncode == 0, p.stderr[-300:])
    rep = json.loads(js.read_text())
    org1 = [x for x in rows(WEEK1) if x["Boosted"] == "No"]
    org2 = [x for x in rows(WEEK2) if x["Boosted"] == "No"]
    for metric, col in (("views", "Views"), ("saves", "Saves"), ("shares", "Shares"), ("follows", "Follows"),
                        ("average_watch_seconds", "Average watch time")):
        row = next(m for m in rep["metrics"] if m["metric"] == metric)
        exp_prev = statistics.median(float(x[col]) for x in org1)
        exp_cur = statistics.median(float(x[col]) for x in org2)
        exp_tot = sum(float(x[col]) for x in org2)
        r.check(f"{metric}: medians and total match an independent recomputation",
                row["previous"]["median"] == round(exp_prev, 2) and row["current"]["median"] == round(exp_cur, 2)
                and row["current"]["total"] == round(exp_tot, 2), str(row))
        r.check(f"{metric}: percent change matches",
                row["median_change"]["percent"] == round((exp_cur - exp_prev) / exp_prev * 100, 1))
    views = next(m for m in rep["metrics"] if m["metric"] == "views")
    r.check("the boosted post is excluded from organic figures",
            views["current"]["n"] == len(org2) and 14200.0 != views["current"]["max"])
    r.check("followers change is reported from the owner's counts",
            rep["followers"]["change"]["absolute"] == 4388 - 4210)
    ratio = next(m for m in rep["metrics"] if m["metric"] == "saves_per_1k_views")
    exp = statistics.median(float(x["Saves"]) / float(x["Views"]) * 1000 for x in org2)
    r.check("a calculated ratio is labeled calculation and matches", ratio["kind"] == "calculation"
            and ratio["current"]["median"] == round(exp, 2))
    r.check("a ratio has no meaningless total", ratio["current"]["total"] == "Unavailable"
            and ratio["total_change"]["absolute"] == "Unavailable")
    r.check("missing metrics stay Unavailable in the comparison",
            next(m for m in rep["metrics"] if m["metric"] == "link_clicks")["current"]["median"] == "Unavailable")
    r.check("post ages are compared and found comparable", rep["post_age"]["comparable"] is True)
    r.check("cautions say a change is not evidence of its cause",
            any("not evidence of its cause" in c for c in rep["cautions"]))
    r.check("markdown table is written", md.read_text().count("|") > 50 and "Cautions" in md.read_text())

    small = run(METRICS, "weekly", str(w1), str(w2), "--min-sample", "10", "--json", str(tmp / "s.json"))
    srep = json.loads((tmp / "s.json").read_text())
    r.check("a week below the owner's minimum sample is flagged too small",
            small.returncode == 0 and all(not m["sample_ok"] for m in srep["metrics"])
            and any("do not support a conclusion" in c for c in srep["cautions"]))

    other = json.loads(w1.read_text())
    other["platform"] = "tiktok"
    (tmp / "tt.json").write_text(json.dumps(other))
    cross = run(METRICS, "weekly", str(tmp / "tt.json"), str(w2))
    r.check("comparing two platforms is refused", cross.returncode == 2 and "platform" in cross.stderr)

    old = json.loads(w1.read_text())
    for post in old["posts"]:
        post["age_days_at_export"] += 30
    (tmp / "old.json").write_text(json.dumps(old))
    aged = run(METRICS, "weekly", str(tmp / "old.json"), str(w2), "--json", str(tmp / "a.json"))
    arep = json.loads((tmp / "a.json").read_text())
    r.check("posts read at different ages are called not comparable",
            aged.returncode == 0 and arep["post_age"]["comparable"] is False
            and any("different ages" in c for c in arep["cautions"]))

    print("\n== outliers ==")
    comp = FX / "research/competitors.csv"
    p = run(METRICS, "outliers", str(comp), str(w1), str(w2), "--metric", "views", "--multiple", "3",
            "--min-baseline", "8", "--map", "published_at=published", "--map", "permalink=url",
            "--json", str(tmp / "o.json"))
    r.check("outlier search succeeds over own snapshots and a competitor CSV", p.returncode == 0, p.stderr[-300:])
    out = json.loads((tmp / "o.json").read_text())
    accounts = {a["account"]: a for a in out["accounts"]}
    comp_rows = rows(comp)
    for acct in ("@ledgerlane.synthetic", "@tradesbooks.synthetic"):
        vals = [float(x["views"]) for x in comp_rows if x["account"] == acct]
        med = statistics.median(vals)
        exp_out = {x["url"] for x in comp_rows if x["account"] == acct and float(x["views"]) >= 3 * med}
        got = {o["permalink"] for o in out["outliers"] if o["account"] == acct}
        r.check(f"{acct}: baseline median and outliers match an independent recomputation",
                accounts[acct]["baseline_median"] == round(med, 2) and got == exp_out, f"{got} vs {exp_out}")
    own_vals = [float(x["Views"]) for x in rows(WEEK1) + rows(WEEK2) if x["Boosted"] == "No"]
    own_med = statistics.median(own_vals)
    r.check("own account baseline excludes the boosted post", accounts["@kestrel.synthetic"]["baseline_median"] == round(own_med, 2)
            and accounts["@kestrel.synthetic"]["posts_with_metric"] == len(own_vals))
    r.check("the boosted post is never an outlier", "KB-0514" not in {o["content_id"] for o in out["outliers"]})
    r.check("own outlier found with its ratio", any(o["content_id"] == "KB-0508" and o["ratio_to_median"] == round(9850 / own_med, 2)
                                                  for o in out["outliers"]))
    small_acct = accounts["@cashflowcoach.synthetic"]
    r.check("an account with too few posts gets no outliers and says how many more are needed",
            small_acct["status"] == "baseline too small" and small_acct["posts_needed"] == 5
            and not [o for o in out["outliers"] if o["account"] == "@cashflowcoach.synthetic"])
    r.check("transcript references travel with competitor outliers",
            {o["transcript_file"] for o in out["outliers"] if o["account"] != "@kestrel.synthetic"}
            == {"ledgerlane-06.txt", "tradesbooks-05.txt"})
    r.check("outliers are ranked by ratio", [o["ratio_to_median"] for o in out["outliers"]]
            == sorted((o["ratio_to_median"] for o in out["outliers"]), reverse=True))
    r.check("the settings travel with the result and are called the owner's",
            out["settings"]["multiple"] == 3.0 and "not a performance standard" in out["settings"]["note"])

    print("\n== csv-safe ==")
    p = run(METRICS, "csv-safe", str(WEEK2), str(tmp / "safe.csv"))
    safe_rows = rows(tmp / "safe.csv")
    r.check("formula cell is prefixed so a spreadsheet will not evaluate it",
            p.returncode == 0 and next(x for x in safe_rows if x["Post ID"] == "KB-0510")["Description"].startswith("'="))
    r.check("negative numbers are not mistaken for formulas", '"cells_neutralized": 1' in p.stdout)

    print("\n== number parsing ==")
    sys.path.insert(0, str(METRICS.parent))
    import social_metrics as sm  # noqa: E402
    cases = {"12,034": 12034, "1.2K": 1200, "3.4M": 3400000, "45%": 45, "0:32": 32, "1:02:03": 3723, "-3": -3, "12.5s": 12.5}
    r.check("parse_number handles commas, K/M, percents, durations, negatives",
            all(sm.parse_number(k) == v for k, v in cases.items()))
    r.check("empty and placeholder cells are not numbers",
            all(_raises(sm.parse_number, x) for x in ("", "--", "N/A", "Unavailable")))

    print("\n== originality check ==")
    src = FX / "research/source-text/tradesbooks-05.txt"
    copied = tmp / "copied.txt"
    copied.write_text("I priced this job wrong and here's exactly what it cost me. It was a kitchen remodel. "
                      "I quoted it off square footage like I always do, and then the bill came.")
    p = run(ORIG, "--source", str(src), "--remix", str(copied))
    res = json.loads(p.stdout)
    r.check("a remix that reuses the source's sentences fails", p.returncode == 5 and res["result"] == "fail"
            and res["longest_shared_run_words"] > 7)
    rewritten = tmp / "rewritten.txt"
    rewritten.write_text("I watched a client lose money on the biggest job of his year. He quoted a renovation "
                         "the way he quotes everything, by the square foot. Nobody counted the tear-out, the dump "
                         "runs, or the three trips back when the homeowner changed the faucets. So here's what we "
                         "changed. Tear-out gets its own line. Trips after the second are billed. Fixture swaps go "
                         "on a change order before anything is ordered. Comment COSTING and I'll send you the sheet.")
    p = run(ORIG, "--source", str(src), "--remix", str(rewritten))
    res = json.loads(p.stdout)
    r.check("a remix with the same structure and new words passes", p.returncode == 0 and res["result"] == "pass", p.stdout[-300:])
    own_src = FX / "research/source-text/KB-0508.txt"
    p = run(ORIG, "--source", str(own_src), "--remix", str(own_src), "--own-content")
    r.check("the owner's own words are reported, not blocked, with --own-content",
            p.returncode == 0 and json.loads(p.stdout)["own_content"] is True)
    common_src, common_rmx = tmp / "common-src.txt", tmp / "common-rmx.txt"
    common_src.write_text("Margins matter more than revenue, and it is what it is when the quote goes out. Cash wins.")
    common_rmx.write_text("Clients hate change orders, and it is what it is if you skip them. Send one before buying fixtures.")
    p = run(ORIG, "--source", str(common_src), "--remix", str(common_rmx))
    res = json.loads(p.stdout)
    r.check("a shared run made only of common words does not count as copying",
            p.returncode == 0 and res["longest_shared_run_words"] == 0, p.stdout[-200:])
    tiny = tmp / "tiny.txt"
    tiny.write_text("too short")
    r.check("a remix under ten words is rejected as bad input", run(ORIG, "--source", str(src), "--remix", str(tiny)).returncode == 2)

    print("\n== safe zone ==")
    r.check("safe-zone helper passes a box inside margins", run(SAFE, "--canvas", "1080x1920", "--margins",
            "top=220,right=90,bottom=420,left=90", "--box", "x=90,y=1180,w=900,h=150").returncode == 0)
    r.check("safe-zone helper fails a box across the bottom margin", run(SAFE, "--canvas", "1080x1920", "--margins",
            "top=220,right=90,bottom=420,left=90", "--box", "x=90,y=1420,w=900,h=150").returncode == 5)

    print("\n== tools run on the macOS system Python too ==")
    sys_py = "/usr/bin/python3"
    if Path(sys_py).exists():
        p = subprocess.run([sys_py, str(METRICS), "weekly", str(w1), str(w2)], capture_output=True, text=True)
        q = subprocess.run([sys_py, str(ORIG), "--source", str(src), "--remix", str(rewritten)], capture_output=True, text=True)
        ver = subprocess.run([sys_py, "--version"], capture_output=True, text=True).stdout.strip()
        r.check(f"metrics and originality tools run on {ver}", p.returncode == 0 and q.returncode == 0, p.stderr[-200:] + q.stderr[-200:])
    else:
        r.notrun("tools on the system Python", "no /usr/bin/python3")
    return r.finish(json_out)


def _raises(fn, arg) -> bool:
    try:
        fn(arg)
        return False
    except ValueError:
        return True


if __name__ == "__main__":
    sys.exit(main())
