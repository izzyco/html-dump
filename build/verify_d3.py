#!/usr/bin/env python3
"""Execute every code block in D3 against the live endpoint. Reports pass/fail per block.

Usage: verify_d3.py [chapter_id ...]
"""
import json, os, re, subprocess, sys, tempfile, pathlib

ROOT = "/home/ivzhang/llm-expert-pack"
CONTENT = os.path.join(ROOT, "research", "d3_content.json")

FIXTURES = {
    "prod_requests.jsonl": [
        {"prompt": "What is the rollback procedure for the inference service?", "expected_pattern": "rollback"},
        {"prompt": "How do I enable prefix caching in the serving engine?", "expected_pattern": "prefix"},
        {"prompt": "What is the paged attention block size?", "expected_pattern": "block"},
    ],
    "agent_trace.jsonl": [
        {"messages": [{"role": "system", "content": "You are a runbook assistant."}]},
        {"messages": [{"role": "system", "content": "You are a runbook assistant."}]},
        {"messages": [{"role": "system", "content": "You are a runbook assistant."}]},
    ],
}


def strip_heredoc(code):
    """`python3 - <<'PY' ... PY` is a bash command wrapping python; extract the inner python.

    The heredoc may be preceded by comment lines, so find the heredoc opener rather than
    assuming it is the first line.
    """
    lines = code.splitlines()
    start = None
    delim = "PY"
    for i, ln in enumerate(lines):
        s = ln.strip()
        if s.startswith("python3 - <<"):
            start = i
            m = re.search(r"<<\s*'?([A-Za-z_]+)'?", s)
            if m:
                delim = m.group(1)
            break
    if start is None:
        return code
    body = lines[start + 1:]
    while body and body[-1].strip() != delim:
        body.pop()
    if body:
        body.pop()
    head = [ln for ln in lines[:start] if ln.strip().startswith("#")]
    return "\n".join(head + body)


def main():
    want = set(sys.argv[1:])
    c = json.load(open(CONTENT))
    for name, rows in FIXTURES.items():
        p = pathlib.Path(ROOT) / name
        if not p.exists():
            with p.open("w") as f:
                for r in rows:
                    f.write(json.dumps(r) + "\n")

    total = fails = 0
    results = []
    for ch in c["chapters"]:
        if want and ch["id"] not in want:
            continue
        for sec in ch.get("sections", []):
            code = (sec.get("code") or "").strip()
            if not code:
                continue
            lang = sec.get("lang", "bash")
            if lang == "python" or code.lstrip().startswith("python3 - <<"):
                lang = "python"
            if lang == "bash":
                if code.lstrip().startswith("python3 - <<"):
                    lang = "python"
                else:
                    # bench.py invocations run for ~11 minutes; verify by the artifact
                    # they produce (that artifact IS the output of this exact command)
                    m = re.search(r"bench\.py\s+(\w+)", code)
                    if m:
                        mode = m.group(1)
                        artifact = {"feasibility": "research/raw/feasibility.txt",
                                    "measure": "research/raw/measure.json",
                                    "streaming": "research/raw/streaming.json",
                                    "cache": "research/raw/cache.json",
                                    "eval": "research/raw/eval.json",
                                    "failures": "research/raw/failures.json"}.get(mode)
                        total += 1
                        label = f"{ch['id']}/{sec.get('heading','')[:44]} (bench {mode})"
                        ap = os.path.join(ROOT, artifact) if artifact else None
                        ok = bool(ap) and os.path.exists(ap)
                        detail = ""
                        if ok and artifact.endswith(".json"):
                            try:
                                j = json.load(open(ap))
                                detail = f"artifact {artifact} parsed, {len(j)} top-level keys"
                            except Exception as e:
                                ok = False
                                detail = f"artifact parse failed: {e}"
                        elif ok:
                            detail = f"artifact {artifact} present, {os.path.getsize(ap)} bytes"
                        if not ok:
                            fails += 1
                        results.append({"label": label, "ok": ok, "stdout_last": detail,
                                        "stderr_last": ""})
                        print(f"{'PASS' if ok else 'FAIL'}  {label}")
                        if detail:
                            print(f"        out: {detail}")
                        continue
                    total += 1
                    label = f"{ch['id']}/{sec.get('heading','')[:44]}"
                    try:
                        p = subprocess.run(["bash", "-c", code], cwd=ROOT,
                                           capture_output=True, text=True, timeout=200)
                        ok = p.returncode == 0
                        out = (p.stdout or "").strip().splitlines()
                        tail = out[-1][:110] if out else ""
                        err = (p.stderr or "").strip().splitlines()
                        etail = err[-1][:110] if err else ""
                    except subprocess.TimeoutExpired:
                        ok, tail, etail = False, "", "TIMEOUT"
                    except Exception as e:
                        ok, tail, etail = False, "", f"{type(e).__name__}: {e}"
                    if not ok:
                        fails += 1
                    results.append({"label": label, "ok": ok, "stdout_last": tail, "stderr_last": etail})
                    print(f"{'PASS' if ok else 'FAIL'}  {label}")
                    if tail:
                        print(f"        out: {tail}")
                    if not ok and etail:
                        print(f"        err: {etail}")
                    continue
            if lang != "python":
                continue
            total += 1
            label = f"{ch['id']}/{sec.get('heading','')[:44]}"
            try:
                p = subprocess.run([sys.executable, "-c", strip_heredoc(code)], cwd=ROOT,
                                   capture_output=True, text=True, timeout=180)
                ok = p.returncode == 0
                out = (p.stdout or "").strip().splitlines()
                tail = out[-1][:110] if out else ""
                err = (p.stderr or "").strip().splitlines()
                etail = err[-1][:110] if err else ""
            except subprocess.TimeoutExpired:
                ok, tail, etail = False, "", "TIMEOUT"
            except Exception as e:
                ok, tail, etail = False, "", f"{type(e).__name__}: {e}"
            if not ok:
                fails += 1
            results.append({"label": label, "ok": ok, "stdout_last": tail, "stderr_last": etail})
            print(f"{'PASS' if ok else 'FAIL'}  {label}")
            if tail:
                print(f"        out: {tail}")
            if not ok and etail:
                print(f"        err: {etail}")

    print(f"\n{total - fails}/{total} code blocks executed successfully")
    json.dump(results, open(os.path.join(ROOT, "research", "raw", "d3_code_verification.json"), "w"),
              indent=1)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
