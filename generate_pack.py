#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the Old Pinnie Parlour pinball SFX pack via Sonilo.

Reads the API key from the local secrets file (never prints it).
Stops cleanly on HTTP 402 / insufficient credits.
Skips clips that already exist so the run is resumable.
"""
from __future__ import annotations

import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

# Always flush so a long pack run is visible in logs.
try:
    sys.stdout.reconfigure(line_buffering=True)
    sys.stderr.reconfigure(line_buffering=True)
except Exception:
    pass

PACK = Path(__file__).resolve().parent
JOBS_PATH = PACK / "jobs.json"
SFX = PACK / "sfx"
KEY_FILE = Path(r"E:\Projects\mix-apps\MiX-Underground\secrets\sonilo-api-key.txt")
API = "https://api.sonilo.com"
POLL_INTERVAL = 3.0
POLL_TIMEOUT = 360.0
UA = "MiX-OldPinnieParlour-SFX/1.0"


def load_key() -> str:
    if not KEY_FILE.is_file():
        return ""
    for line in KEY_FILE.read_text(encoding="utf-8-sig").splitlines():
        line = line.replace("\ufeff", "").strip()
        if line and not line.startswith("#"):
            return line
    return ""


def multipart(fields: dict[str, str]) -> tuple[bytes, str]:
    boundary = f"SoniloPy{int(time.time() * 1000)}"
    parts: list[bytes] = []
    for name, value in fields.items():
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(parts), boundary


def http_json(
    method: str,
    url: str,
    token: str,
    body: bytes | None = None,
    content_type: str | None = None,
) -> dict:
    headers = {"Authorization": f"Bearer {token}", "User-Agent": UA}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        try:
            data = json.loads(err_body)
        except json.JSONDecodeError:
            data = {"error": err_body or str(e)}
        data["_http"] = e.code
        return data


def http_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def print_account(token: str) -> None:
    usage = http_json("GET", f"{API}/v1/account/usage", token)
    services = http_json("GET", f"{API}/v1/account/services", token)
    me = http_json("GET", f"{API}/v1/account", token)
    print("=== sonilo account (no secrets) ===")
    if me.get("_http"):
        print("account:", me.get("error", me.get("_http")))
    else:
        safe = {k: v for k, v in me.items() if "key" not in k.lower() and "token" not in k.lower()}
        print("account keys:", sorted(safe.keys()))
        for k in ("email", "plan", "balance", "credits", "status"):
            if k in safe:
                print(f"  {k}: {safe[k]}")
    print("usage:", json.dumps(usage, indent=2)[:2000])
    print("services:", json.dumps(services, indent=2)[:2000])


def start_task(token: str, job: dict) -> tuple[str | None, int]:
    fields = {
        "prompt": job["prompt"],
        "audio_format": "wav",
        "duration": str(int(job.get("duration", 2))),
    }
    body, boundary = multipart(fields)
    data = http_json(
        "POST",
        API + "/v1/text-to-sfx",
        token,
        body,
        f"multipart/form-data; boundary={boundary}",
    )
    code = int(data.get("_http") or 200)
    if "task_id" in data:
        return str(data["task_id"]), code
    print("  start failed:", {k: v for k, v in data.items() if k != "prompt"}, file=sys.stderr)
    return None, code


def poll_task(token: str, task_id: str) -> dict | None:
    deadline = time.time() + POLL_TIMEOUT
    while time.time() < deadline:
        data = http_json("GET", f"{API}/v1/tasks/{task_id}", token)
        status = str(data.get("status", ""))
        if status == "succeeded":
            return data
        if status == "failed":
            print("  task failed:", data.get("error", data), file=sys.stderr)
            return None
        if data.get("_http") and int(data["_http"]) >= 400:
            print("  poll error:", data, file=sys.stderr)
            return None
        time.sleep(POLL_INTERVAL)
    print("  timeout", task_id, file=sys.stderr)
    return None


def save_audio(data: dict, dest: Path) -> bool:
    audio = data.get("audio")
    entries = audio if isinstance(audio, list) else ([audio] if isinstance(audio, dict) else [])
    if not entries:
        print("  no audio entries", file=sys.stderr)
        return False
    url = str(entries[0].get("url", ""))
    if not url:
        print("  no url", file=sys.stderr)
        return False
    blob = http_bytes(url)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(blob)
    print(f"  saved {dest.relative_to(PACK)} ({len(blob)} bytes)")
    return True


def write_catalog(jobs: list[dict]) -> None:
    entries = []
    for job in jobs:
        rel = Path("sfx") / job["folder"] / f"{job['id']}.wav"
        path = PACK / rel
        if not path.is_file() or path.stat().st_size < 1000:
            continue
        entries.append(
            {
                "id": job["id"],
                "file": rel.as_posix(),
                "folder": job["folder"],
                "type": job.get("type", ""),
                "label": job["label"],
                "duration_requested": job.get("duration"),
                "bytes": path.stat().st_size,
                "source": "sonilo-text-to-sfx",
                "machine": {
                    "generic": "Generic arcade pinball",
                    "old-pinnie": "The Old Pinnie",
                    "front-glass": "Front Glass",
                    "grok-special": "Grok Special",
                    "judgment": "Judgment",
                    "squish-mellow": "Squish Mellow",
                }.get(job["folder"], job["folder"]),
            }
        )
    catalog = {
        "name": "Old Pinnie Parlour Pinball SFX Pack",
        "version": "1.0.0",
        "parlour": "https://theoldpinnieparlour.grok.me/",
        "count": len(entries),
        "folders": sorted({e["folder"] for e in entries}),
        "clips": entries,
    }
    (PACK / "catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    lines = [
        "# Sound catalog",
        "",
        "Every filename is the clip id. The label is what the sound is.",
        "",
        f"**{len(entries)} clips** generated.",
        "",
        "| File | Machine | Type | What it is |",
        "|------|---------|------|------------|",
    ]
    for e in entries:
        lines.append(f"| `{e['file']}` | {e['machine']} | {e['type']} | {e['label']} |")
    (PACK / "CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"catalog {len(entries)} clips")


def main() -> int:
    token = load_key()
    if not token:
        print("No Sonilo key at secrets/sonilo-api-key.txt", file=sys.stderr)
        return 2
    jobs = json.loads(JOBS_PATH.read_text(encoding="utf-8"))
    print_account(token)
    ok = 0
    skip = 0
    fail = 0
    stopped = False
    log: list[dict] = []
    t0 = time.time()
    for i, job in enumerate(jobs, 1):
        dest = SFX / job["folder"] / f"{job['id']}.wav"
        if dest.is_file() and dest.stat().st_size > 1000:
            print(f"[{i}/{len(jobs)}] skip existing {job['id']}")
            skip += 1
            ok += 1
            continue
        print(f"[{i}/{len(jobs)}] {job['id']}  —  {job['label']}")
        tid, code = start_task(token, job)
        if code in (401, 402, 403) and not tid:
            print("STOP: credit/auth HTTP", code, file=sys.stderr)
            stopped = True
            log.append({"id": job["id"], "status": "stopped", "http": code})
            break
        if not tid:
            fail += 1
            log.append({"id": job["id"], "status": "start-failed", "http": code})
            continue
        print(f"  task {tid} polling...")
        result = poll_task(token, tid)
        if not result:
            fail += 1
            log.append({"id": job["id"], "status": "fail", "task": tid})
            continue
        if save_audio(result, dest):
            ok += 1
            log.append({"id": job["id"], "status": "ok", "bytes": dest.stat().st_size})
        else:
            fail += 1
            log.append({"id": job["id"], "status": "save-fail", "task": tid})
    write_catalog(jobs)
    (PACK / "generation-log.json").write_text(
        json.dumps(
            {
                "ok": ok,
                "skip": skip,
                "fail": fail,
                "stopped_on_credits": stopped,
                "seconds": round(time.time() - t0),
                "jobs": log,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"done ok={ok} skip={skip} fail={fail} stopped={stopped} sec={round(time.time() - t0)}")
    return 0 if ok and not (fail and not ok) else 1


if __name__ == "__main__":
    raise SystemExit(main())
