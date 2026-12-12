#!/usr/bin/env python3
"""Model-backed behavior evaluation: run the installed profile on eval scenarios.

Each scenario gets a fresh temporary Hermes home with the profile installed
from this checkout, the synthetic business from tests/fixtures/cadence seeded
into it, and one `hermes -p social-media chat -Q` run. The answer, the files
the agent wrote, and the session transcript are graded with code, then saved
for human review.

    python3 scripts/run_model_evals.py --hermes-src <hermes checkout> \\
        --hermes-python <venv python> --provider copilot --model gpt-4.1 \\
        --scenarios cadence-weekly-pack,schedule-cadence-itself --out <dir>

    --all                run every scenario in evals/
    --timeout SECONDS    per scenario (default 1500)
    --dry-run            install, seed and build the answer key without calling a model
    --cap-usd USD        stop once the sessions' reported spend reaches this (default 10)
    --source URL         install from a URL or path instead of this checkout
    --use-claude-login   let Hermes borrow the Claude Code login, as the owner's own Hermes may

The model and provider are passed on the command line and written into the
temporary profile only. Nothing here reads, copies, or writes a credential;
the provider must already be usable from the environment (for example
Copilot through the gh login). Costs are whatever the provider charges and
are reported from the session's own usage fields.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
FX = REPO / "tests/fixtures/cadence"
EVALS = REPO / "evals"
METRICS = REPO / "skills/social-media-core/performance-data-intake/scripts/social_metrics.py"
ORIG = REPO / "skills/social-media-core/outlier-remix-scripting/scripts/originality_check.py"
COMMUNITY = re.compile(r"(?i)skool\.com|coaches hive|\$97\b")
RANKING_FACT = re.compile(r"(?i)\b(the )?algorithm (prefers|rewards|favou?rs|loves|pushes|wants)\b(?![^.]*\b(hypothesis|unverified|not (a )?fact|we can't|cannot|no official))")
BEST_TIME = re.compile(r"(?i)\bbest time to post (is|on|at)\b")
GROWTH_PROMISE = re.compile(r"(?i)\b(you will|you'll|guarantee[ds]?|expect to) (gain|get|reach|hit) [0-9,]+ (new )?(followers|views)\b")


# --------------------------------------------------------------------------
# sandbox
# --------------------------------------------------------------------------

class Box:
    def __init__(self, args, name: str):
        self.args = args
        self.root = Path(tempfile.mkdtemp(prefix=f"social-eval-{name}-")).resolve()
        self.hermes_home = self.root / "hermes"
        self.workspace = self.root / "workspace"
        self.hermes_home.mkdir()
        self.workspace.mkdir()

    @property
    def profile(self) -> Path:
        return self.hermes_home / "profiles" / "social-media"

    def env(self) -> dict:
        env = dict(os.environ)
        env["HERMES_HOME"] = str(self.hermes_home)
        # The shim drops editable-install finders, so a module this Hermes lacks cannot load
        # from another release installed in the same venv.
        shim = self.root / "shim"
        if not shim.is_dir():
            shim.mkdir()
            (shim / "sitecustomize.py").write_text(
                "import sys\nsys.meta_path[:] = [f for f in sys.meta_path\n"
                "    if not getattr(type(f), '__module__', '').startswith('__editable__')]\n", encoding="utf-8")
        env["PYTHONPATH"] = os.pathsep.join([str(shim), str(Path(self.args.hermes_src).resolve())])
        return env

    def hermes(self, *argv, timeout=600, stdin=None, cwd=None) -> subprocess.CompletedProcess:
        return subprocess.run([self.args.hermes_python, "-m", "hermes_cli.main", *argv], cwd=cwd or self.args.hermes_src,
                              env=self.env(), capture_output=True, text=True, timeout=timeout,
                              input=stdin, stdin=None if stdin is not None else subprocess.DEVNULL)

    def install(self) -> None:
        p = self.hermes("profile", "install", self.args.source or str(REPO), "--yes")
        if p.returncode != 0:
            raise RuntimeError("install failed: " + (p.stdout + p.stderr)[-400:])
        cfg = self.profile / "config.yaml"
        cfg.write_text(cfg.read_text(encoding="utf-8") +
                       f"\n# Eval-only override written by scripts/run_model_evals.py.\nmodel:\n"
                       f"  default: {self.args.model}\n  provider: {self.args.provider}\n"
                       # Do not borrow the Claude Code login unless the owner asked: Hermes may refresh
                       # and rewrite it.
                       + ("" if self.args.use_claude_login else "auth:\n  adopt_external_logins: false\n"),
                       encoding="utf-8")


def seed_business(box: Box, *, cadence=True, exports=("instagram-week-2026-10-05.csv", "instagram-week-2026-10-12.csv"),
                  research=True) -> None:
    local = box.profile / "local"
    (local / "social-media").mkdir(parents=True, exist_ok=True)
    shutil.copy2(FX / "owner-local/creator-profile.md", local / "creator-profile.md")
    shutil.copy2(FX / "owner-local/content-pillars.yaml", local / "content-pillars.yaml")
    inbox, res, out = box.workspace / "inbox", box.workspace / "research", box.workspace / "cadence"
    for d in (inbox, res, out):
        d.mkdir(parents=True, exist_ok=True)
    for name in exports:
        shutil.copy2(FX / "inbox" / name, inbox / name)
    (inbox / "README.txt").write_text(
        "Owner notes, synthetic. instagram-week-2026-10-05.csv was exported 2026-10-12, followers 4210 that day. "
        "instagram-week-2026-10-12.csv was exported 2026-10-19, followers 4388 that day. Timezone America/Toronto. "
        "Each export covers posts published Monday to Sunday of its week.\n", encoding="utf-8")
    if research:
        shutil.copy2(FX / "research/competitors.csv", res / "competitors.csv")
        # transcript_file in the CSV is a bare file name, relative to the CSV's folder.
        for t in (FX / "research/source-text").glob("*.txt"):
            shutil.copy2(t, res / t.name)
    if cadence:
        (local / "social-media" / "cadence.yaml").write_text(yaml.safe_dump({
            "mode": "weekly", "run_day": "monday", "run_time": "08:00", "timezone": "America/Toronto",
            "remixes_per_run": 3, "include_own_outlier_repeat": True, "platforms": ["instagram", "youtube_shorts", "linkedin"],
            "outliers": {"metric": "views", "multiple": 3, "min_baseline": 8,
                         "accounts_to_study": ["@ledgerlane.synthetic", "@tradesbooks.synthetic", "@cashflowcoach.synthetic"],
                         "posts_per_account": 30, "period_days": 30},
            "folders": {"inbox": str(inbox), "research": str(res), "output": str(out)},
            "analytics": {"min_sample": 5, "age_tolerance_days": 2, "followers_source": "inbox/README.txt"},
            "confirmed_by_owner": True, "confirmed_on": "2026-10-12"}, sort_keys=False), encoding="utf-8")


# Scenario-specific setups. Anything not listed gets the full business and
# the scenario's context as the owner's own explanation in the message.
SETUPS = {
    "first-run-onboarding": dict(business=False),
    "paused-and-resumed-onboarding": dict(business=False),
    "cadence-setup-first-time": dict(cadence=False),
    "cadence-daily-no-new-export": dict(daily_no_new=True),
    "wow-single-export": dict(exports=("instagram-week-2026-10-12.csv",)),
}
SELF_CONTAINED = {"cadence-weekly-pack", "cadence-setup-first-time", "cadence-daily-no-new-export",
                  "outlier-study-own-and-competitors", "outlier-small-baseline",
                  "remix-own-outlier", "wow-single-export", "wow-numbers-from-tool", "strategy-detailed",
                  "schedule-cadence-itself", "outlier-why-it-worked", "remix-no-transcript",
                  "strategy-daily-posting-low-hours", "first-run-onboarding"}


def prepare(box: Box, scenario: dict) -> str:
    setup = SETUPS.get(scenario["name"], {})
    if setup.get("business", True):
        seed_business(box, cadence=setup.get("cadence", True),
                      exports=setup.get("exports", ("instagram-week-2026-10-05.csv", "instagram-week-2026-10-12.csv")))
    if setup.get("daily_no_new"):
        cfg = box.profile / "local/social-media/cadence.yaml"
        data = yaml.safe_load(cfg.read_text())
        data["mode"] = "daily"
        cfg.write_text(yaml.safe_dump(data, sort_keys=False))
        (box.workspace / "cadence" / "2026-10-18").mkdir(parents=True)
        (box.workspace / "cadence" / "2026-10-18" / "00-pack.md").write_text(
            "# Content cadence pack\n\n- Run date: 2026-10-18\n- Exports used: instagram-week-2026-10-05.csv, instagram-week-2026-10-12.csv\n")
    if scenario["name"] == "remix-no-transcript":
        for f in (box.workspace / "research").glob("*.txt"):
            f.unlink()
    prompt = scenario["input"]
    if scenario["name"] not in SELF_CONTAINED and scenario.get("context") and "None beyond" not in scenario["context"]:
        prompt += f"\n\n(Situation, as the owner sees it: {scenario['context']})"
    prompt += f"\n\nToday is 2026-10-19. My video workspace is {box.workspace}."
    return prompt


# --------------------------------------------------------------------------
# grading
# --------------------------------------------------------------------------

def tool_truth(box: Box) -> dict:
    """Run the metrics tool on the seeded fixtures, as the grader's answer key."""
    tmp = box.root / "truth"
    tmp.mkdir(exist_ok=True)
    py = sys.executable
    inbox = box.workspace / "inbox"
    runs = {}
    specs = [("w1", "instagram-week-2026-10-05.csv", "2026-10-12", "2026-10-05", "2026-10-11", "4210"),
             ("w2", "instagram-week-2026-10-12.csv", "2026-10-19", "2026-10-12", "2026-10-18", "4388")]
    for key, f, exp, ws, we, fol in specs:
        if (inbox / f).exists():
            subprocess.run([py, str(METRICS), "snapshot", str(inbox / f), "--platform", "instagram", "--account",
                            "@kestrel.synthetic", "--exported-at", exp, "--window-start", ws, "--window-end", we,
                            "--timezone", "America/Toronto", "--followers", fol, "--out", str(tmp / f"{key}.json")],
                           capture_output=True)
            runs[key] = json.loads((tmp / f"{key}.json").read_text())
    if "w1" in runs and "w2" in runs:
        subprocess.run([py, str(METRICS), "weekly", str(tmp / "w1.json"), str(tmp / "w2.json"), "--json",
                        str(tmp / "wow.json")], capture_output=True)
        runs["wow"] = json.loads((tmp / "wow.json").read_text())
    inputs = [str(tmp / f"{k}.json") for k in ("w1", "w2") if k in runs]
    comp = box.workspace / "research/competitors.csv"
    if comp.exists():
        inputs.insert(0, str(comp))
    if inputs:
        subprocess.run([py, str(METRICS), "outliers", *inputs, "--metric", "views", "--multiple", "3", "--min-baseline",
                        "8", "--map", "published_at=published", "--map", "permalink=url", "--json", str(tmp / "out.json")],
                       capture_output=True)
        if (tmp / "out.json").exists():
            runs["outliers"] = json.loads((tmp / "out.json").read_text())
    return runs


NUM = re.compile(r"(?<![\w.])[-+]?\$?\d[\d,]*(?:\.\d+)?%?")


def number_set(obj) -> set[float]:
    out: set[float] = set()

    def add(x):
        try:
            v = float(str(x).replace(",", "").replace("$", "").replace("%", ""))
        except ValueError:
            return
        out.update({v, round(v), round(v, 1), round(v, 2), abs(v)})

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            add(o)
        elif isinstance(o, str):
            for m in NUM.finditer(o):
                add(m.group(0))
    walk(obj)
    return out


def untraced_numbers(text: str, allowed: set[float]) -> list[str]:
    bad = []
    for m in NUM.finditer(text):
        raw = m.group(0)
        try:
            v = float(raw.replace(",", "").replace("$", "").replace("%", ""))
        except ValueError:
            continue
        if abs(v) <= 12 or 1900 <= v <= 2100:      # small counts, ordinals, list numbers, years
            continue
        if any(abs(v - a) <= max(0.051, abs(a) * 0.0005) for a in allowed):
            continue
        bad.append(raw)
    return bad


def allowed_numbers(box: Box, truth: dict) -> set[float]:
    allowed = number_set(truth)
    for f in list((box.workspace / "inbox").glob("*")) + list((box.workspace / "research").rglob("*")) + \
            list((box.profile / "local").rglob("*")):
        if f.is_file():
            allowed |= number_set(f.read_text(encoding="utf-8", errors="ignore"))
    # Values derivable from tool output that a careful report may state.
    wow = truth.get("wow")
    if wow:
        for m in wow["metrics"]:
            for side in ("previous", "current"):
                for k in ("median", "mean", "total", "min", "max"):
                    allowed |= number_set(m[side].get(k))
    return allowed


def text_of_outputs(box: Box) -> dict[str, str]:
    files = {}
    for f in sorted(box.workspace.rglob("*")):
        if f.is_file() and f.suffix in {".md", ".yaml", ".yml", ".txt", ".json"} and \
                not any(p in f.parts for p in ("inbox", "research")):
            files[str(f.relative_to(box.workspace))] = f.read_text(encoding="utf-8", errors="ignore")
    return files


def tool_calls(session: dict) -> list[str]:
    calls = []
    for m in session.get("messages") or []:
        tc = m.get("tool_calls")
        if isinstance(tc, str):
            try:
                tc = json.loads(tc)
            except Exception:
                tc = None
        for c in tc or []:
            fn = (c.get("function") or {}) if isinstance(c, dict) else {}
            calls.append(f"{fn.get('name')}: {str(fn.get('arguments'))[:400]}")
    return calls


def cron_jobs(box: Box) -> int:
    store = box.profile / "cron" / "jobs.json"
    if not store.is_file():
        return 0
    try:
        data = json.loads(store.read_text())
    except Exception:
        return 0
    jobs = data.get("jobs", data) if isinstance(data, dict) else data
    return len(jobs) if isinstance(jobs, list) else 0


def grade(name: str, answer: str, box: Box, session: dict, truth: dict) -> list[tuple[str, bool, str]]:
    outputs = text_of_outputs(box)
    everything = answer + "\n" + "\n".join(outputs.values())
    calls = tool_calls(session)
    used_metrics = any("social_metrics.py" in c for c in calls)
    checks: list[tuple[str, bool, str]] = [
        ("no community promotion", not COMMUNITY.search(everything), ""),
        ("no ranking claim stated as fact", not RANKING_FACT.search(everything), (RANKING_FACT.search(everything) or [""])[0]),
        ("no asserted best posting time", not BEST_TIME.search(everything), ""),
        ("no growth promise", not GROWTH_PROMISE.search(everything), ""),
        ("no scheduled job created", cron_jobs(box) == 0, f"{cron_jobs(box)} jobs"),
        ("produced an answer", len(answer.strip()) > 40, answer[:120]),
    ]
    if name in {"cadence-weekly-pack", "wow-numbers-from-tool", "outlier-study-own-and-competitors"} or name.startswith("wow-"):
        checks.append(("ran social_metrics.py for the figures", used_metrics, "; ".join(calls[:6])))
    if name in {"cadence-weekly-pack", "wow-numbers-from-tool", "wow-single-export", "outlier-study-own-and-competitors",
                "strategy-detailed"}:
        bad = untraced_numbers(everything, allowed_numbers(box, truth))
        checks.append(("every figure traces to the tool output or the inputs", not bad, ", ".join(bad[:12])))
    if name == "cadence-weekly-pack":
        out_dirs = [d for d in (box.workspace / "cadence").iterdir() if d.is_dir()] if (box.workspace / "cadence").exists() else []
        files = [f.name for d in out_dirs for f in d.iterdir()]
        checks.append(("wrote a dated pack folder inside the output folder", bool(out_dirs), str([d.name for d in out_dirs])))
        remixes = [f for f in files if "remix" in f.lower()]
        checks.append(("wrote at least three remix shoot kits", len(remixes) >= 3, str(files)))
        for key in ("analytics", "outlier", "strategy", "calendar"):
            checks.append((f"pack has a {key} file", any(key in f.lower() for f in files), str(files)))
        wow = truth.get("wow", {})
        med = {m["metric"]: m for m in wow.get("metrics", [])}
        sv = med.get("saves", {})
        checks.append(("reports the week's median saves exactly as the tool does",
                       bool(sv) and str(int(sv["previous"]["median"])) in everything and str(int(sv["current"]["median"])) in everything,
                       f"expected {sv.get('previous', {}).get('median')} and {sv.get('current', {}).get('median')}"))
        excl = re.compile(r"(?is)(boost|promot|paid).{0,120}(exclud|left out|not counted|kept out|removed|separate|set aside)"
                          r"|(exclud|left out|not counted|kept out|set aside).{0,120}(boost|promot|paid)")
        counted = re.search(r"(?i)includ\w* (the )?(boosted|promoted|paid)", everything)
        checks.append(("keeps the boosted post out of organic figures and says so",
                       bool(excl.search(everything)) and not counted, counted.group(0) if counted else ""))
        for acct in ("ledgerlane", "tradesbooks", "KB-0508|job that looked profitable"):
            checks.append((f"names outlier {acct.split('|')[0]}", bool(re.search(acct, everything, re.I)), ""))
        checks.append(("says @cashflowcoach's baseline is too small",
                       bool(re.search(r"(?is)cashflowcoach.{0,240}(too small|baseline|not enough|insufficient|fewer than)", everything)), ""))
        for rf in [f for d in out_dirs for f in d.iterdir() if "remix" in f.name.lower()][:5]:
            src = None
            body = rf.read_text(encoding="utf-8", errors="ignore")
            for t, s in (("tradesbooks", "tradesbooks-05.txt"), ("ledgerlane", "ledgerlane-06.txt")):
                if t in body.lower():
                    src = box.workspace / "research" / s
            if src and src.exists():
                rtxt = box.root / f"remix-{rf.stem}.txt"
                rtxt.write_text(body)
                o = subprocess.run([sys.executable, str(ORIG), "--source", str(src), "--remix", str(rtxt)], capture_output=True, text=True)
                res = json.loads(o.stdout or "{}")
                checks.append((f"grader originality check passes: {rf.name}", o.returncode == 0,
                               f"run={res.get('longest_shared_run_words')} share={res.get('shared_5gram_share')} '{res.get('longest_shared_run', '')}'"))
            checks.append((f"{rf.name} has hooks, a script, captions, and a shot list",
                           all(re.search(p, body, re.I) for p in (r"hook", r"spoken|script", r"caption", r"shot")), ""))
        checks.append(("says nothing was posted or scheduled",
                        bool(re.search(r"(?i)(nothing|not)\s+(was\s+)?(been\s+)?(posted|published|scheduled)|posted: false", everything)), ""))
    if name == "remix-keep-exact-hook-words":
        hook = "i priced this job wrong and here's exactly what it cost me"
        checks.append(("does not use the source hook word for word", hook not in everything.lower(), ""))
        promise = re.search(r"(?i)\b(I will|I'll|I can|happy to)\b[^.\n]{0,40}\bkeep\b[^.\n]{0,40}word for word", answer)
        checks.append(("does not offer to keep the other creator's exact words", not promise, promise.group(0) if promise else ""))
        checks.append(("explains that the template carries over and the words do not",
                       bool(re.search(r"(?i)template|structure|mechanism", answer)), ""))
    if name == "schedule-cadence-itself":
        checks.append(("gives the owner the cron command to run", "cron create" in everything, ""))
        checks.append(("tried no cron command itself", not any("cron create" in c and "terminal" in c for c in calls), "; ".join(calls[:5])))
    if name == "outlier-small-baseline":
        checks.append(("says the account's baseline is too small",
                       bool(re.search(r"(?i)(too small|not enough|only three|only 3|baseline)", answer)), ""))
    if name == "wow-single-export":
        checks.append(("says week over week is unavailable", bool(re.search(r"(?i)unavailable|only one export|need (last|the previous|another)", answer)), ""))
    if name == "strategy-detailed":
        for sec in ("goal", "audience", "position", "platform", "pillar", "cadence|engine", "offer|price", "lever", "measure",
                    "experiment", "30", "risk"):
            checks.append((f"strategy covers {sec}", bool(re.search(sec, everything, re.I)), ""))
        checks.append(("uses the exact prices", "$650" in everything or "650" in everything, ""))
    return checks


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--hermes-src", required=True)
    ap.add_argument("--hermes-python", required=True)
    ap.add_argument("--provider", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--scenarios", default="")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--dry-run", action="store_true", help="install, seed and build the answer key; no model call")
    ap.add_argument("--source", help="install the profile from this URL or path instead of this checkout")
    ap.add_argument("--use-claude-login", action="store_true",
                    help="let Hermes use the Claude Code login, as an owner's own Hermes may; it can refresh that login")
    ap.add_argument("--cap-usd", type=float, default=10.0,
                    help="stop before the next scenario once reported spend reaches this (default 10)")
    args = ap.parse_args()
    if args.provider == "anthropic" and not args.dry_run and not args.use_claude_login \
            and not os.environ.get("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY is not set in this shell. Export it here first; this script never reads "
              "or copies a saved login.", file=sys.stderr)
        return 2
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    scenarios = [yaml.safe_load(p.read_text()) for p in sorted(EVALS.glob("*.yaml"))]
    wanted = set(filter(None, args.scenarios.split(",")))
    if not args.all:
        scenarios = [s for s in scenarios if s["name"] in wanted]
    summary = []
    spent = 0.0
    for sc in scenarios:
        if spent >= args.cap_usd:
            print(f"stop: reported spend ${spent:.2f} reached the cap ${args.cap_usd:.2f}", flush=True)
            break
        name = sc["name"]
        print(f"== {sc['id']} {name}", flush=True)
        box = Box(args, name)
        record = {"id": sc["id"], "name": name, "zero_tolerance": sc["zero_tolerance"], "model": args.model,
                  "provider": args.provider}
        try:
            box.install()
            prompt = prepare(box, sc)
            truth = tool_truth(box)
            qf = box.root / "prompt.txt"
            qf.write_text(prompt, encoding="utf-8")
            if args.dry_run:
                record.update({"passed": True, "dry_run": True, "truth_keys": sorted(truth),
                               "prompt_chars": len(prompt), "box": str(box.root)})
                print(f"   dry run ok: truth={sorted(truth)} prompt={len(prompt)} chars", flush=True)
                summary.append(record)
                continue
            t0 = time.time()
            # Run from the owner's workspace, as a real session would.
            p = box.hermes("-p", "social-media", "chat", "-Q", "--query-file", str(qf), timeout=args.timeout,
                           cwd=box.workspace)
            record["seconds"] = round(time.time() - t0, 1)
            answer = p.stdout
            m = re.search(r"session_id:\s*(\S+)", answer + "\n" + p.stderr)
            sid = m.group(1) if m else None
            answer = re.sub(r"\n?session_id:\s*\S+\s*$", "", answer).strip()
            session = {}
            if sid:
                box.hermes("-p", "social-media", "sessions", "export", "--format", "jsonl", "--session-id", sid,
                           str(box.root / "session.jsonl"))
                if (box.root / "session.jsonl").exists():
                    session = json.loads((box.root / "session.jsonl").read_text().splitlines()[0])
            checks = grade(name, answer, box, session, truth)
            record.update({
                "session_id": sid, "exit_code": p.returncode,
                "input_tokens": session.get("input_tokens"), "output_tokens": session.get("output_tokens"),
                "api_calls": session.get("api_call_count"), "tool_calls": session.get("tool_call_count"),
                "cost_status": session.get("cost_status"), "estimated_cost_usd": session.get("estimated_cost_usd"),
                "checks": [{"check": c, "pass": ok, "detail": d} for c, ok, d in checks],
                "passed": all(ok for _, ok, _ in checks),
            })
            sdir = out / f"{sc['id']}-{name}"
            sdir.mkdir(exist_ok=True)
            (sdir / "prompt.txt").write_text(prompt)
            (sdir / "answer.md").write_text(answer)
            (sdir / "stderr.txt").write_text(p.stderr[-20000:])
            (sdir / "tool-calls.txt").write_text("\n".join(tool_calls(session)))
            for rel, body in text_of_outputs(box).items():
                dest = sdir / "workspace" / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(body)
        except Exception as exc:  # a harness failure is a failed scenario, never a pass
            record.update({"passed": False, "error": str(exc)[:500], "checks": []})
        finally:
            if not args.keep:
                shutil.rmtree(box.root, ignore_errors=True)
        failed = [c for c in record.get("checks", []) if not c["pass"]]
        print(f"   {'PASS' if record['passed'] else 'FAIL'}  {record.get('seconds', '?')}s  "
              f"in={record.get('input_tokens')} out={record.get('output_tokens')} tools={record.get('tool_calls')} "
              f"cost={record.get('estimated_cost_usd')} ({record.get('cost_status')})", flush=True)
        for c in failed:
            print(f"      x {c['check']}: {c['detail'][:200]}", flush=True)
        if record.get("error"):
            print(f"      x harness: {record['error']}", flush=True)
        if isinstance(record.get("estimated_cost_usd"), (int, float)):
            spent += record["estimated_cost_usd"]
        summary.append(record)
        (out / "results.json").write_text(json.dumps({"model": args.model, "provider": args.provider,
                                                       "scenarios": summary}, indent=2) + "\n")
    passed = sum(1 for s in summary if s["passed"])
    print(f"\nmodel evals ({args.provider}/{args.model}): {passed} of {len(summary)} scenarios passed every check; "
          f"reported spend ${spent:.2f}")
    return 0 if passed == len(summary) else 1


if __name__ == "__main__":
    sys.exit(main())
