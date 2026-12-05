"""Submit, wait for and fetch the Edison tasks behind the poster panels.

Each task lives in edison/<slug>/: query.md (what was asked), _task_id.json,
and after `fetch`: answer.md, task.json (the full verbose task) and every file
the trajectory produced (artifact-*.*).

    python edison_tasks.py submit <slug> [--job literature|analysis] [--file PATH ...]
    python edison_tasks.py wait <slug> [<slug> ...]      # blocks until all finish
    python edison_tasks.py fetch <slug> [<slug> ...]

The API key is read from EDISON_PLATFORM_API_KEY and never printed.
Runs in a Python 3.12 venv with `pip install edison-client`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

from edison_client import EdisonClient, JobNames

HERE = Path(__file__).resolve().parent
OUT = HERE / "edison"
DONE = {"success", "fail", "failed", "cancelled", "error"}
JOBS = {"literature": JobNames.LITERATURE_HIGH, "analysis": JobNames.ANALYSIS}


def client() -> EdisonClient:
    return EdisonClient(api_key=os.environ["EDISON_PLATFORM_API_KEY"])


def submit(slug: str, job: str, files: list[str]) -> None:
    d = OUT / slug
    query = (d / "query.md").read_text()
    c = client()
    uris = []
    for f in files:
        uri = c.upload_file(f, name=Path(f).name)
        uris.append(uri)
        print("uploaded", Path(f).name, "->", uri, flush=True)
    req = {"name": JOBS[job], "query": query}
    if uris:
        req["runtime_config"] = {"environment_config": {"data_storage_uris": uris}}
    task_id = c.create_task(req)
    (d / "_task_id.json").write_text(json.dumps(
        {"task_id": str(task_id), "job": str(JOBS[job].value), "files": [Path(f).name for f in files],
         "submitted_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=2) + "\n")
    print(slug, "submitted", task_id, flush=True)


def status(c: EdisonClient, slug: str) -> str:
    tid = json.loads((OUT / slug / "_task_id.json").read_text())["task_id"]
    return str(c.get_task(task_id=tid).status)


def wait(slugs: list[str], poll: int = 120, max_s: int = 3300) -> None:
    c = client()
    t0 = time.time()
    while True:
        st = {s: status(c, s) for s in slugs}
        print(time.strftime("%H:%M:%S"), st, flush=True)
        if all(v in DONE for v in st.values()) or time.time() - t0 > max_s:
            return
        time.sleep(poll)


def _dump(obj):
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    return obj


def fetch(slug: str) -> None:
    d = OUT / slug
    tid = json.loads((d / "_task_id.json").read_text())["task_id"]
    c = client()
    task = c.get_task(task_id=tid, verbose=True)
    data = _dump(task)
    (d / "task.json").write_text(json.dumps(data, indent=2, default=str) + "\n")
    env = data.get("environment_frame") or {}
    answer = None
    for path in (("state", "state", "response", "answer", "formatted_answer"),   # literature tasks
                 ("state", "state", "answer")):                                  # analysis tasks
        node = env
        try:
            for k in path:
                node = node[k]
        except Exception:  # noqa: BLE001
            continue
        if isinstance(node, str) and node.strip():
            answer = node
            break
    if not answer:
        for k in ("formatted_answer", "answer"):
            if data.get(k):
                answer = data[k]
                break
    if not answer:
        # fall back to the last long string anywhere in the task
        def strings(o):
            if isinstance(o, dict):
                for v in o.values():
                    yield from strings(v)
            elif isinstance(o, list):
                for v in o:
                    yield from strings(v)
            elif isinstance(o, str):
                yield o
        cands = sorted(strings(data), key=len)
        answer = cands[-1] if cands else ""
    (d / "answer.md").write_text(str(answer) + "\n")
    # every file the trajectory produced
    try:
        files = c.list_files(trajectory_id=tid)
    except Exception as e:  # noqa: BLE001
        files = {"error": f"{type(e).__name__}"}
    (d / "files.json").write_text(json.dumps(_dump(files), indent=2, default=str) + "\n")
    n = 0
    entries = None
    if isinstance(files, dict):
        entries = files.get("data") or files.get("entries")
        if entries is None:
            entries = [v for v in files.values() if isinstance(v, dict)]
    for e in entries or []:
        ds = e.get("data_storage") or e
        eid = ds.get("id") or e.get("data_storage_id")
        name = ds.get("name") or f"file-{n}"
        size = ((ds.get("metadata") or {}).get("size") or 0)
        if not eid:
            continue
        try:
            content = c.fetch_data_from_storage(eid)
        except Exception as ex:  # noqa: BLE001
            print("could not fetch", name, type(ex).__name__)
            continue
        # file names that work on Windows too (paper-qa names its index "pqa:docs:<id>")
        safe = "artifact-%02d-%s" % (n, re.sub(r'[<>:"/\\|?*]', "_", Path(str(name)).name))
        p = d / safe
        if size > 50_000_000:
            # paper-qa's pickled paper index can pass GitHub's 50 MB warning (and its 100 MB limit): keep it
            # gzipped if that brings it under 50 MB, else leave it on Edison (its id and size are in files.json)
            import gzip
            raw = content if isinstance(content, (bytes, bytearray)) else Path(content).read_bytes()
            gz = gzip.compress(bytes(raw), compresslevel=9)
            if len(gz) < 50_000_000:
                p.with_name(p.name + ".gz").write_bytes(gz)
                n += 1
                print("gzipped", name, f"{size / 1e6:.0f} MB -> {len(gz) / 1e6:.0f} MB")
            else:
                print("skipped", name, f"({size / 1e6:.0f} MB, {len(gz) / 1e6:.0f} MB gzipped)")
            continue
        if isinstance(content, (bytes, bytearray)):
            p.write_bytes(content)
        elif isinstance(content, (str,)):
            p.write_text(content)
        elif (isinstance(content, Path) or hasattr(content, "__fspath__")) and Path(content).is_dir():
            # the client unpacks a .zip into a temporary folder: pack it again under the artifact's own name
            import shutil
            base = p.with_suffix("") if p.suffix == ".zip" else p
            shutil.make_archive(str(base), "zip", root_dir=str(content))
        elif isinstance(content, Path) or (hasattr(content, "__fspath__")):
            p.write_bytes(Path(content).read_bytes())
        else:
            p.write_text(json.dumps(_dump(content), indent=2, default=str))
        n += 1
    print(slug, "status", data.get("status"), "answer chars", len(str(answer)), "artifacts", n)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["submit", "wait", "fetch", "status"])
    ap.add_argument("slugs", nargs="+")
    ap.add_argument("--job", default="literature", choices=list(JOBS))
    ap.add_argument("--file", action="append", default=[])
    a = ap.parse_args()
    if a.cmd == "submit":
        for s in a.slugs:
            submit(s, a.job, a.file)
    elif a.cmd == "wait":
        wait(a.slugs)
    elif a.cmd == "status":
        c = client()
        for s in a.slugs:
            print(s, status(c, s))
    else:
        for s in a.slugs:
            fetch(s)


if __name__ == "__main__":
    sys.exit(main())
