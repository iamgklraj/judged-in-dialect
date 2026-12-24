"""Reproducibility record: the local models, the serving setup, the hardware and the runs.

    python3 scripts/repro_table.py [results/<name>/<timestamp> ...] [--tex paper/tables/tab_repro_models.tex]

Reads model metadata from the running Ollama server (/api/tags, /api/show; nothing is loaded
or generated), the version and settings of every server start on record in Ollama's server
logs, and the hardware from macOS. Each run directory given adds its creation time and, if it
calls a model, the server starts that were up while it was written, its judges' decoding settings
and its judge statistics. Runs that only read saved runs (the power analysis, the parse-path
audits) are listed but take no part in the serving record or the caption's dates.

The serving settings recorded (environment.json and the table) are those of the server starts
that served the given runs, not of the server that is up now: another project's GPU job may run
with another context length. Ollama keeps the current log (server.log) and the five before it
(server-1.log ... server-5.log), so each record also saves the starts it found, and later
records fall back on them for starts the logs have dropped.
Writes results/repro/<timestamp>/{models.csv, environment.json, runs.csv} and, with --tex, a
LaTeX table of the models whose "% run:" comments cite that record and each run given.
"""

import argparse
import hashlib
import json
import platform
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml
from researchkit import RunDir

HOST = "http://localhost:11434"
# role, Ollama tag; the order is the paper's
MODELS = [("judge", "llama3.1:8b"), ("judge", "gemma3:12b"), ("judge", "phi4:14b"), ("judge", "qwen2.5:14b"),
          ("judge", "gpt-oss:20b"), ("meaning filter, normalizer", "mistral-nemo:12b"),
          ("control paraphraser", "olmo2:7b")]
LOG_DIR = Path.home() / ".ollama" / "logs"   # server.log: the current server start; server-<n>.log: earlier ones
REPRO_DIR = Path("results") / "repro"        # earlier records keep the server starts the logs have dropped
SETTINGS = ("OLLAMA_CONTEXT_LENGTH", "OLLAMA_FLASH_ATTENTION", "OLLAMA_KV_CACHE_TYPE", "OLLAMA_NUM_PARALLEL",
            "OLLAMA_MAX_LOADED_MODELS", "OLLAMA_KEEP_ALIVE")
START_MARKS = (b'msg="server config"', b"Listening on ")   # the first lines each server start writes
DECODING = ("temperature", "seed", "max_tokens")


def _api(path: str, body: "dict | None" = None) -> dict:
    req = urllib.request.Request(HOST + path, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def _warn(msg: str) -> None:
    print(f"warning: {msg}", file=sys.stderr)


def _utc(stamp: str) -> datetime:
    """A run stamp (20261017T203107Z) or an ISO time (2026-10-17T16:31:05.424-04:00), in UTC."""
    if re.fullmatch(r"\d{8}T\d{6}Z", stamp):
        return datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(stamp).astimezone(timezone.utc)


def _iso(t: "datetime | None") -> "str | None":
    return t.strftime("%Y-%m-%dT%H:%M:%SZ") if t else None


def _rel(p: Path) -> str:
    """A run directory as the paper's "% run:" comments write it (relative to the project folder)."""
    try:
        return p.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def _join(values) -> str:
    return "/".join(dict.fromkeys("" if v is None else str(v) for v in values))


def _one(values):
    """The value all of them share, the list of distinct values when they differ, None for none."""
    distinct = list(dict.fromkeys(values))
    return distinct[0] if len(distinct) == 1 else (distinct or None)


def model_rows() -> list:
    tags = {m["name"]: m for m in _api("/api/tags")["models"]}
    rows = []
    for role, tag in MODELS:
        if tag not in tags:
            rows.append({"role": role, "tag": tag, "present": False})
            continue
        show = _api("/api/show", {"model": tag})
        info, det = show.get("model_info") or {}, show.get("details") or {}
        arch = info.get("general.architecture", "")
        template = show.get("template") or ""
        rows.append({"role": role, "tag": tag, "present": True, "digest": tags[tag]["digest"],
                     "family": det.get("family"), "parameter_size": det.get("parameter_size"),
                     "parameter_count": info.get("general.parameter_count"),
                     "quantization": det.get("quantization_level"), "format": det.get("format"),
                     "trained_context": info.get(f"{arch}.context_length"),
                     "capabilities": ",".join(show.get("capabilities") or []),
                     "template_sha256": hashlib.sha256(template.encode()).hexdigest(),
                     "template_inserts_date": "currentDate" in template,
                     "modified_at": tags[tag].get("modified_at")})
    return rows


def _marked_lines(path: Path) -> list:
    """The lines of one (possibly GB-sized) log file that hold one of START_MARKS, in order."""
    out, carry = [], b""
    with path.open("rb") as f:
        while chunk := f.read(1 << 22):
            buf = carry + chunk
            cut = buf.rfind(b"\n") + 1
            buf, carry = buf[:cut], buf[cut:]
            if any(m in buf for m in START_MARKS):
                out += [line for line in buf.split(b"\n") if any(m in line for m in START_MARKS)]
    if any(m in carry for m in START_MARKS):
        out.append(carry)
    return [line.decode("utf-8", errors="replace") for line in out]


def server_starts(log_dir: Path = LOG_DIR) -> list:
    """Every Ollama server start on record, oldest first: its time (UTC), log file, version and
    SETTINGS, from the "server config" and "Listening on ... (version ...)" lines it writes. A start
    counts as up until the next one."""
    starts = []
    for path in sorted(log_dir.glob("server*.log")):
        for line in _marked_lines(path):
            if 'msg="server config"' in line:
                when = re.match(r"time=(\S+)", line)
                if when:
                    found = {k: re.search(rf"\b{k}:(\S*)", line) for k in SETTINGS}
                    starts.append({"start": _utc(when.group(1)), "log": path.name, "version": None,
                                   **{k: m.group(1) if m else None for k, m in found.items()}})
            elif starts and starts[-1]["log"] == path.name and starts[-1]["version"] is None:
                version = re.search(r"\(version ([^)\s]+)\)", line)
                starts[-1]["version"] = version.group(1) if version else None
    return _chain(starts)


def _chain(starts: list) -> list:
    """Oldest first, each start up until the next one."""
    starts = sorted(starts, key=lambda s: s["start"])
    for s, nxt in zip(starts, starts[1:] + [None]):
        s["end"] = nxt["start"] if nxt else None
    return starts


def recorded_starts(records: Path = REPRO_DIR) -> list:
    """The server starts that earlier records saved in environment.json, so that a start the logs
    have dropped since (Ollama keeps six logs) stays on record."""
    out = []
    for path in sorted(records.glob("*/environment.json")):
        try:
            saved = json.loads(path.read_text(encoding="utf-8")).get("server_starts_on_record") or []
            out += [{**s, "start": _utc(s["start"]), "recorded_in": s.get("recorded_in") or path.parent.as_posix()}
                    for s in saved if isinstance(s, dict) and s.get("start")]
        except (OSError, ValueError, AttributeError, TypeError):
            continue
    return out


def merge_starts(logged: list, recorded: list) -> list:
    """The logged starts and the recorded ones the logs no longer hold (same second: the log wins)."""
    by_second = {_iso(s["start"]): {k: v for k, v in s.items() if k != "end"} for s in recorded}
    by_second.update({_iso(s["start"]): {k: v for k, v in s.items() if k != "end"} for s in logged})
    return _chain(list(by_second.values()))


def run_window(run: Path, meta: dict) -> tuple:
    """(created, last write) in UTC: meta.json's created_utc and the newest file in the run."""
    created = _utc(meta["created_utc"]) if meta.get("created_utc") else None
    mtimes = [p.stat().st_mtime for p in run.rglob("*") if p.is_file() and not p.is_symlink()]
    last = datetime.fromtimestamp(max(mtimes), timezone.utc) if mtimes else created
    return created, last


def serving(starts: list, t0: "datetime | None", t1: "datetime | None") -> "list | None":
    """The server starts that were up at some time in [t0, t1]; None when the one up at t0 is not
    on record (older than the logs and the earlier records)."""
    if t0 is None or not starts or starts[0]["start"] > t0:
        return None
    t1 = max(t0, t1 or t0)
    return [s for s in starts if s["start"] <= t1 and (s["end"] is None or s["end"] > t0)]


def calls_models(run: Path, config_text: str) -> bool:
    """Whether a run sent model requests: its config names an Ollama model, or it kept judge
    statistics or a record of the Ollama server (server.json, the test-retest)."""
    return ("ollama:" in config_text or (run / "judge_stats.csv").exists()
            or (run / "server.json").exists())


def _read(run: Path) -> tuple:
    meta = json.loads((run / "meta.json").read_text(encoding="utf-8")) if (run / "meta.json").exists() else {}
    text = (run / "config.yaml").read_text(encoding="utf-8") if (run / "config.yaml").exists() else ""
    cfg = yaml.safe_load(text) if text else None
    return meta, text, cfg if isinstance(cfg, dict) else {}


def run_rows(runs: list, starts: list) -> tuple:
    """(rows, served): one row per judge of each run (one per run without judge_stats.csv), and,
    per run, the server starts that served it (None: not on record; empty: it calls no model)."""
    rows, served = [], {}
    for r in runs:
        meta, text, cfg = _read(r)
        created, last = run_window(r, meta)
        uses = calls_models(r, text)
        up = served[_rel(r)] = serving(starts, created, last) if uses else []
        row = {"run": _rel(r), "created_utc": meta.get("created_utc"), "last_write_utc": _iso(last),
               "calls_models": uses,
               "server_starts": _join(_iso(s["start"]) for s in up) if up else None,
               "ollama_version": _join(s.get("version") for s in up) if up else None,
               **{k: _join(s.get(k) for s in up) if up else None for k in SETTINGS}}
        stats = r / "judge_stats.csv"
        if stats.exists():
            jcfg = cfg.get("judge") or {}
            named = {j.get("name"): j for j in cfg.get("judges") or [] if isinstance(j, dict)}
            for s in pd.read_csv(stats).itertuples():
                j = named.get(s.judge, {})
                rows.append({**row, "judge": s.judge, "spec": getattr(s, "spec", None),
                             **{k: j.get(k, jcfg.get(k)) for k in DECODING},
                             "prompts": s.prompts, "cached": s.cached, "failed": s.failed,
                             "mean_latency_s": s.mean_latency_s})
        else:
            rows.append(row)
    return rows, served


def first_use(runs: list) -> dict:
    """Ollama tag -> the earliest start (UTC) of a given run whose config.yaml names ollama:<tag>."""
    first = {}
    for r in runs:
        meta, text, _ = _read(r)
        if not meta.get("created_utc"):
            continue
        t = _utc(meta["created_utc"])
        for _, tag in MODELS:
            if re.search(rf"ollama:{re.escape(tag)}(?![\w.:-])", text):
                first[tag] = min(first.get(tag, t), t)
    return first


def serving_record(starts: list, served: dict) -> dict:
    """What environment.json says about serving: the settings and versions of the server starts
    that served the given runs (with no runs given: of the server up now), every start on record,
    and the runs whose server is no longer on record."""
    used = {s["start"]: s for up in served.values() for s in up or ()}
    chosen = [used[k] for k in sorted(used)] if served else starts[-1:]
    return {"server_settings": {k: _one(s.get(k) for s in chosen) for k in SETTINGS},
            "served_versions": _one(s.get("version") for s in chosen),
            "served_by": [_iso(s["start"]) for s in chosen],
            "runs_not_on_record": [r for r, up in served.items() if up is None],
            "server_starts_on_record": [{**s, "start": _iso(s["start"]), "end": _iso(s["end"])} for s in starts]}


def hardware() -> dict:
    def profile(kind: str) -> list:
        return subprocess.run(["system_profiler", kind], capture_output=True, text=True).stdout.splitlines()
    keep = ("Model Name", "Model Identifier", "Chip", "Total Number of Cores", "Memory")
    out = {k: v.strip() for line in profile("SPHardwareDataType") if ":" in line
           for k, v in [line.strip().split(":", 1)] if k in keep}
    gpu = [line.split(":", 1)[1].strip() for line in profile("SPDisplaysDataType")
           if line.strip().startswith("Total Number of Cores:")]
    if gpu:
        out["GPU Cores"] = gpu[0]
    out["macOS"] = platform.mac_ver()[0]
    return out


def esc(s) -> str:
    return str(s).replace("_", r"\_").replace("&", r"\&")


def _values(v) -> list:
    return [("?" if x is None else str(x)) for x in (v if isinstance(v, list) else [v])]


def caption(env: dict, runs: pd.DataFrame) -> str:
    """The table caption, from the record: serving version and settings, hardware, decoding, dates."""
    st, hw = env["server_settings"], env["hardware"]
    version = esc("/".join(_values(env.get("served_versions"))))
    ctx = "/".join(f"{int(v):,}" if v.isdigit() else v for v in _values(st.get("OLLAMA_CONTEXT_LENGTH")))
    slots = "/".join(_values(st.get("OLLAMA_NUM_PARALLEL")))
    flash = "/".join({"false": "off", "true": "on"}.get(v, v) for v in _values(st.get("OLLAMA_FLASH_ATTENTION")))
    kv = _values(st.get("OLLAMA_KV_CACHE_TYPE"))          # empty: Ollama's default, f16
    cpu = (hw.get("Total Number of Cores") or "?").split()[0]
    cores = f"{cpu} CPU and {hw['GPU Cores']} GPU cores" if hw.get("GPU Cores") else f"{cpu} CPU cores"
    memory = esc(hw.get("Memory", "?")).replace(" GB", r"\,GB")
    machine = (f"{esc(hw.get('Model Name', '?'))} ({esc(hw.get('Model Identifier', '?'))}; "
               f"{esc(hw.get('Chip', '?'))} with {cores}, {memory} of memory; macOS {esc(hw.get('macOS', '?'))})")
    text = (f"Local models. All are served by Ollama {version} on one {machine}, with "
            + ("one request slot" if slots == "1" else f"{esc(slots)} request slots")
            + f", a {esc(ctx)}-token context, flash attention {esc(flash)} and "
            + ("the default f16 KV cache" if kv == [""] else f"a {esc('/'.join(v or 'f16' for v in kv))} KV cache")
            + ".")
    if "temperature" in runs and runs["temperature"].notna().any():
        temps = "/".join(f"{x:g}" for x in sorted(set(runs["temperature"].dropna())))
        seeds = "/".join(str(int(x)) for x in sorted(set(runs["seed"].dropna())))
        text += f" Judges decode at temperature {temps} with seed {seeds}."
    model_runs = runs[runs["calls_models"].astype(bool)] if "calls_models" in runs else runs
    created = sorted(set(model_runs["created_utc"].dropna())) if "created_utc" in model_runs else []
    if created:
        d0, d1 = (_utc(c).date().isoformat() for c in (created[0], created[-1]))
        text += (f" The runs that use these models started between {d0} and {d1} (UTC)." if d0 != d1
                 else f" The runs that use these models started on {d0} (UTC).")
    return text


def tex(models: pd.DataFrame, env: dict, run_path: Path, runs: pd.DataFrame) -> str:
    lines = [f"% run: {_rel(run_path)} (models.csv, environment.json, runs.csv); generated by scripts/repro_table.py",
             "% The runs it covers (runs.csv); the caption's serving settings and dates come from those"
             " that call a model:"]
    lines += [f"% run: {r} (meta.json)" for r in (dict.fromkeys(runs["run"]) if "run" in runs else ())]
    lines += [r"\begin{table}", r"\caption{" + caption(env, runs) + "}",
              r"\label{tab:repro-models}", r"\centering\small", r"\setlength{\tabcolsep}{4pt}",
              r"\begin{tabular}{lllll}", r"\toprule", r"Role & Ollama tag & Digest & Quantization & Parameters \\",
              r"\midrule"]
    for m in models[models.present].itertuples():
        lines.append(f"{esc(m.role)} & \\texttt{{{esc(m.tag)}}} & \\texttt{{{m.digest[:12]}}} & "
                     f"{esc(m.quantization)} & {esc(m.parameter_size)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table}", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="*", type=Path, help="saved run directories to record")
    ap.add_argument("--tex", type=Path, help="also write the LaTeX model table here")
    args = ap.parse_args()
    for r in args.runs:
        if not r.is_dir():
            ap.error(f"not a run directory: {r}")

    models = pd.DataFrame(model_rows())
    first = first_use(args.runs)
    models["first_cited_use_utc"] = [_iso(first.get(t)) for t in models.tag]
    for m in models.itertuples():
        if not m.present:
            _warn(f"{m.tag} is not on this Ollama server: the table leaves it out")
        elif first.get(m.tag) and m.modified_at and _utc(m.modified_at) > first[m.tag]:
            _warn(f"{m.tag} was pulled or changed ({m.modified_at}) after a cited run used it "
                  f"({_iso(first[m.tag])}): its digest may not be the one that run used")
    starts = merge_starts(server_starts(), recorded_starts())
    rows, served = run_rows(args.runs, starts)
    record = serving_record(starts, served)
    for r in record["runs_not_on_record"]:
        created = next((x["created_utc"] for x in rows if x["run"] == r), None)
        _warn(f"{r}: " + ("the server start it ran on is in neither the Ollama logs nor an earlier record"
                          if created else "no created_utc in its meta.json") + "; its serving settings are not recorded")
    for k, v in [*record["server_settings"].items(), ("version", record["served_versions"])]:
        if isinstance(v, list):
            _warn(f"the cited runs were served with different {k} values {v}: see runs.csv")
    env = {"ollama": _api("/api/version"), **record, "hardware": hardware(), "python": sys.version.split()[0]}

    run = RunDir("results", "repro", {"runs": [_rel(r) for r in args.runs], "tex": str(args.tex) if args.tex else None})
    models.to_csv(run.file("models.csv"), index=False)
    run.save_json("environment.json", env)
    runs = pd.DataFrame(rows)
    runs.to_csv(run.file("runs.csv"), index=False)
    if args.tex:
        args.tex.parent.mkdir(parents=True, exist_ok=True)
        args.tex.write_text(tex(models, env, run.path, runs), encoding="utf-8")
    pd.set_option("display.width", 220, "display.max_columns", 20)
    print(models.drop(columns=["template_sha256"], errors="ignore").to_string(index=False))
    print(json.dumps({k: v for k, v in env.items() if k != "server_starts_on_record"}, indent=1))
    print(f"-> {run.path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
