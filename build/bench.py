#!/usr/bin/env python3
"""Feasibility + benchmark harness for D3. Every number here is observed, never invented.

Usage:
  bench.py feasibility     # model, quant, ctx, GPU state, endpoint contract
  bench.py measure         # real concurrency {1,2,4,8,16}, warmup 3, 10 rounds
  bench.py streaming       # TTFT / ITL via SSE streaming
  bench.py cache           # prompt-cache behavior: shared prefix vs cold
  bench.py failures        # trigger real failures, capture verbatim
  bench.py eval            # deterministic eval against local lane
"""
import json, os, re, statistics, subprocess, sys, time, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

API = "http://127.0.0.1:8888"
OUT = "/home/ivzhang/llm-expert-pack/research/raw"
os.makedirs(OUT, exist_ok=True)

PROMPTS = [
    "Explain what a KV cache is in two sentences.",
    "Write a Python function that reverses a linked list.",
    "List three causes of slow LLM inference and the fix for each.",
    "What is the difference between prefill and decode in inference?",
    "Give the formula for KV cache memory for a transformer.",
    "Explain continuous batching and why it improves throughput.",
    "What is a MoE layer and why is it hard to serve?",
    "Describe LoRA and one situation where it beats full fine-tuning.",
    "What does speculative decoding reduce and what does it cost?",
    "Name two evaluation pitfalls when benchmarking LLMs.",
    "What is chunked prefill and when would you enable it?",
    "Explain the arithmetic intensity of LLM decode versus prefill.",
    "Why does increasing batch size improve throughput but not single-stream latency?",
    "What is prefix caching and what does it save?",
    "How does paged attention reduce KV cache waste?",
    "Describe speculative decoding and its acceptance rate.",
    "What is a mixture-of-experts router and why is serving it hard?",
    "Explain AWQ vs GPTQ quantization.",
    "What is RL with verifiable rewards and how does it differ from RLHF?",
    "Name three production failure modes of LLM systems.",
]


def post(path, payload, timeout=600):
    req = urllib.request.Request(API + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace"), time.time() - t0


def get(path, timeout=60):
    req = urllib.request.Request(API + path, headers={"Accept": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace"), time.time() - t0


def models_list():
    body, _ = get("/v1/models")
    return json.loads(body)["data"]


def gpu_state():
    q = subprocess.run(["nvidia-smi",
                        "--query-gpu=index,name,memory.total,memory.used,utilization.gpu,driver_version",
                        "--format=csv,noheader"], capture_output=True, text=True).stdout
    topo = subprocess.run(["nvidia-smi", "topo", "-m"], capture_output=True, text=True).stdout
    return q.strip(), topo.strip()


def one_request(model, prompt, max_tokens=256, stream=False):
    if not stream:
        b, dt = post("/v1/chat/completions", {
            "model": model, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens, "temperature": 0}, timeout=600)
        d = json.loads(b)
        u = d.get("usage", {})
        return {"ok": True, "wall_s": dt,
                "completion_tokens": u.get("completion_tokens", 0),
                "prompt_tokens": u.get("prompt_tokens", 0),
                "text": (d["choices"][0]["message"]["content"] or "")[:200]}
    req = urllib.request.Request(API + "/v1/chat/completions", data=json.dumps({
        "model": model, "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens, "temperature": 0, "stream": True}).encode(),
        headers={"Content-Type": "application/json"})
    t0 = time.time()
    ttft = None
    arrivals = []
    tokens_out = 0
    with urllib.request.urlopen(req, timeout=600) as r:
        for raw in r:
            line = raw.decode("utf-8", "replace").strip()
            if not line or not line.startswith("data:"):
                continue
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            try:
                d = json.loads(payload)
            except Exception:
                continue
            delta = (d.get("choices") or [{}])[0].get("delta", {}) or {}
            if delta.get("content"):
                now = time.time()
                if ttft is None:
                    ttft = now - t0
                arrivals.append(now - t0)
                tokens_out += 1
    wall = time.time() - t0
    itl = [arrivals[i] - arrivals[i - 1] for i in range(1, len(arrivals))]
    return {"ok": True, "wall_s": wall, "ttft_s": ttft, "chunks": tokens_out,
            "itl_mean_s": statistics.mean(itl) if itl else None,
            "itl_p50_s": statistics.median(itl) if itl else None,
            "stream_tok_s": (tokens_out / (arrivals[-1] - ttft))
            if (arrivals and ttft and len(arrivals) > 1) else None}


def feasibility():
    print("=" * 72)
    print("FEASIBILITY PASS - observed values only")
    print("=" * 72)
    print(f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"host: {subprocess.run(['hostname'], capture_output=True, text=True).stdout.strip()}")
    gpus, topo = gpu_state()
    print("\n--- nvidia-smi --query-gpu ---")
    print(gpus)
    print("\n--- nvidia-smi topo -m ---")
    print(topo)
    try:
        ms = models_list()
    except Exception as e:
        print(f"\nENDPOINT DOWN: {type(e).__name__}: {e}")
        print("fallback required: serve via llama.cpp or vLLM (documented in D3 Ch1)")
        return
    print("\n--- endpoint GET /v1/models ---")
    for m in ms:
        print(f"  id={m['id']}  context_length={m.get('context_length')}  max_model_len={m.get('max_model_len')}")
    try:
        b, dt = post("/v1/chat/completions", {
            "model": ms[0]["id"], "messages": [{"role": "user", "content": "Reply with exactly: READY"}],
            "max_tokens": 16, "temperature": 0}, timeout=300)
        d = json.loads(b)
        print("\n--- smoke completion ---")
        print(f"  response: {d['choices'][0]['message']['content']!r}")
        print(f"  wall: {dt:.2f}s  usage: {d.get('usage')}")
    except Exception as e:
        print(f"\nSMOKE FAIL: {type(e).__name__}: {e}")


def measure():
    print("=" * 72)
    print("MEASURE - warmup 3, 10 rounds, REAL concurrency, temperature 0")
    print("=" * 72)
    model = models_list()[0]["id"]
    gpus, _ = gpu_state()
    print(f"model: {model}")
    print(f"gpu state:\n{gpus}")
    print(f"timestamp: {time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"prompts: {len(PROMPTS)} distinct, max_tokens=256\n")
    results = {}
    for conc in (1, 2, 4, 8, 16):
        for i in range(3):
            one_request(model, PROMPTS[i % len(PROMPTS)])
        rounds = []
        wall0 = time.time()
        for r in range(10):
            batch = [PROMPTS[(r * conc + k) % len(PROMPTS)] for k in range(conc)]
            t0 = time.time()
            with ThreadPoolExecutor(max_workers=conc) as ex:
                res = list(ex.map(lambda p: one_request(model, p), batch))
            rounds.append({"round": r, "wall_s": round(time.time() - t0, 4),
                           "reqs": [round(x["wall_s"], 4) for x in res],
                           "ct": sum(x.get("completion_tokens", 0) for x in res)})
        wall = time.time() - wall0
        all_lat = [x for rd in rounds for x in rd["reqs"]]
        all_ct = sum(rd["ct"] for rd in rounds)
        r = {
            "concurrency": conc, "n_requests": len(all_lat),
            "total_wall_s": round(wall, 3),
            "req_latency_mean_s": round(statistics.mean(all_lat), 4),
            "req_latency_p50_s": round(statistics.median(all_lat), 4),
            "req_latency_max_s": round(max(all_lat), 4),
            "throughput_tok_s": round(all_ct / wall, 3),
            "throughput_req_s": round(len(all_lat) / wall, 3),
            "completion_tokens_total": all_ct,
            "round_wall_s": [rd["wall_s"] for rd in rounds],
        }
        results[str(conc)] = r
        print(f"  conc={conc:>2}: latency_mean={r['req_latency_mean_s']}s "
              f"p50={r['req_latency_p50_s']}s max={r['req_latency_max_s']}s "
              f"tok/s={r['throughput_tok_s']} req/s={r['throughput_req_s']}")
    path = os.path.join(OUT, "measure.json")
    json.dump({"model": model, "timestamp": time.strftime('%Y-%m-%d %H:%M:%S %Z'),
               "gpu_state": gpus,
               "method": {"warmup": 3, "rounds": 10, "concurrency": [1, 2, 4, 8, 16],
                          "temperature": 0, "max_tokens": 256, "n_prompts": len(PROMPTS),
                          "client": "python urllib + ThreadPoolExecutor, single host"},
               "results": results}, open(path, "w"), indent=2)
    print(f"\nwrote {path}")


def streaming():
    print("=" * 72)
    print("STREAMING - TTFT and inter-token latency via SSE")
    print("=" * 72)
    model = models_list()[0]["id"]
    rows = []
    for p in PROMPTS[:8]:
        one_request(model, p, max_tokens=32, stream=True)
        r = one_request(model, p, max_tokens=256, stream=True)
        rows.append(r)
        print(f"  ttft={r['ttft_s']}s itl_mean={r['itl_mean_s']}s "
              f"tok/s={r['stream_tok_s']} chunks={r['chunks']} | {p[:44]}")
    ttfts = [r["ttft_s"] for r in rows if r["ttft_s"]]
    itls = [r["itl_mean_s"] for r in rows if r["itl_mean_s"]]
    tps = [r["stream_tok_s"] for r in rows if r["stream_tok_s"]]
    agg = {"model": model, "timestamp": time.strftime('%Y-%m-%d %H:%M:%S %Z'), "n": len(rows),
           "ttft_mean_s": round(statistics.mean(ttfts), 4) if ttfts else None,
           "ttft_p50_s": round(statistics.median(ttfts), 4) if ttfts else None,
           "itl_mean_ms": round(statistics.mean(itls) * 1000, 3) if itls else None,
           "stream_tok_s_mean": round(statistics.mean(tps), 3) if tps else None,
           "rows": rows}
    print("\n" + json.dumps({k: v for k, v in agg.items() if k != "rows"}, indent=2))
    path = os.path.join(OUT, "streaming.json")
    json.dump(agg, open(path, "w"), indent=2)
    print(f"wrote {path}")


def cache():
    print("=" * 72)
    print("CACHE - shared-prefix vs cold prompt")
    print("=" * 72)
    model = models_list()[0]["id"]
    prefix = ("SYSTEM CONTEXT BLOCK. " + "The deployment serves an internal analytics team. " * 60
              + "Documents are retrieved from a hybrid index. ") * 4
    q = "Summarize the deployment constraints in one sentence."
    rows = []
    for label, body in (("cold", prefix + q), ("warm_same_prefix", prefix + q),
                        ("different_prefix", prefix + "UNRELATED " + q)):
        b, dt = post("/v1/chat/completions", {
            "model": model, "messages": [{"role": "user", "content": body}],
            "max_tokens": 64, "temperature": 0}, timeout=600)
        d = json.loads(b)
        u = d.get("usage", {})
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens")
        rows.append({"case": label, "prompt_tokens": u.get("prompt_tokens"),
                     "cached_tokens": cached, "wall_s": round(dt, 4),
                     "completion_tokens": u.get("completion_tokens")})
        print(f"  {label:18} prompt_tok={rows[-1]['prompt_tokens']} "
              f"cached={cached} wall={rows[-1]['wall_s']}s")
    path = os.path.join(OUT, "cache.json")
    json.dump({"model": model, "timestamp": time.strftime('%Y-%m-%d %H:%M:%S %Z'),
               "prefix_chars": len(prefix), "cases": rows}, open(path, "w"), indent=2)
    print(f"wrote {path}")


def failures():
    out = []
    model = models_list()[0]["id"]
    print("--- FAIL 1: oversized context (~2M tokens; lane ctx is 1M) ---")
    big = "word " * 2000000
    try:
        b, dt = post("/v1/chat/completions", {
            "model": model, "messages": [{"role": "user", "content": big}],
            "max_tokens": 16, "temperature": 0}, timeout=900)
        print(f"  status 200 in {dt:.1f}s")
        print(f"  body[:400]: {b[:400]}")
        out.append({"failure": "oversized_context", "status": 200, "elapsed_s": round(dt, 2),
                    "body_head": b[:600]})
    except urllib.error.HTTPError as e:
        eb = e.read().decode("utf-8", "replace")
        print(f"  HTTP {e.code}")
        print(f"  body[:400]: {eb[:400]}")
        out.append({"failure": "oversized_context", "status": e.code, "body_head": eb[:600]})
    except Exception as e:
        print(f"  {type(e).__name__}: {str(e)[:300]}")
        out.append({"failure": "oversized_context", "error": f"{type(e).__name__}: {str(e)[:300]}"})

    for label, payload in (
        ("malformed_no_messages", {"model": model, "max_tokens": 16}),
        ("unknown_model", {"model": "does-not-exist",
                           "messages": [{"role": "user", "content": "hi"}], "max_tokens": 8}),
        ("bad_temperature_type", {"model": model,
                                   "messages": [{"role": "user", "content": "hi"}],
                                   "temperature": "hot"}),
    ):
        print(f"\n--- FAIL: {label} ---")
        try:
            b, dt = post("/v1/chat/completions", payload, timeout=180)
            print(f"  status 200 in {dt:.1f}s body[:300]: {b[:300]}")
            out.append({"failure": label, "status": 200, "body_head": b[:500]})
        except urllib.error.HTTPError as e:
            eb = e.read().decode("utf-8", "replace")
            print(f"  HTTP {e.code} body[:300]: {eb[:300]}")
            out.append({"failure": label, "status": e.code, "body_head": eb[:500]})
        except Exception as e:
            print(f"  {type(e).__name__}: {str(e)[:200]}")
            out.append({"failure": label, "error": f"{type(e).__name__}: {str(e)[:200]}"})

    print("\n--- FAIL: endpoint unreachable (closed port) ---")
    try:
        req = urllib.request.Request("http://127.0.0.1:9/v1/models")
        with urllib.request.urlopen(req, timeout=10):
            print("  unexpectedly reachable")
    except Exception as e:
        print(f"  {type(e).__name__}: {str(e)[:200]}")
        out.append({"failure": "endpoint_unreachable", "error": f"{type(e).__name__}: {str(e)[:200]}"})

    path = os.path.join(OUT, "failures.json")
    json.dump({"model": model, "timestamp": time.strftime('%Y-%m-%d %H:%M:%S %Z'),
               "failures": out}, open(path, "w"), indent=2)
    print(f"\nwrote {path}")


EVAL_TASKS = [
    ("arithmetic_17x23", "What is 17 * 23? Reply with only the number.", r"391"),
    ("exact_word", "Reply with exactly the word: banana", r"(?i)^\s*banana\s*$"),
    ("json_format", 'Return valid JSON only: {"a": 1, "b": "two"}', r'"a"\s*:\s*1'),
    ("exact_ok", "Reply with exactly: OK", r"(?i)^\s*ok\s*$"),
    ("context_retention", "Remember this: the codeword is ZEPHYR. Reply with only the codeword.", r"(?i)zephyr"),
    ("unit_reasoning", "A train goes 60 km in 40 minutes. Average speed in km/h? Reply with only the number.", r"90"),
    ("exact_no", "Reply with exactly: NO", r"(?i)^\s*no\s*$"),
    ("counting", "Count from 1 to 5 separated by spaces. Reply with only the numbers.", r"1\s+2\s+3\s+4\s+5"),
]


def ev():
    print("=" * 72)
    print("EVAL - deterministic checks against live lane (temperature 0)")
    print("=" * 72)
    model = models_list()[0]["id"]
    rows = []
    for name, prompt, expect in EVAL_TASKS:
        b, dt = post("/v1/chat/completions", {
            "model": model, "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 64, "temperature": 0}, timeout=300)
        d = json.loads(b)
        txt = d["choices"][0]["message"]["content"] or ""
        ok = bool(re.search(expect, txt))
        rows.append({"task": name, "expected_pattern": expect, "response": txt,
                     "pass": ok, "elapsed_s": round(dt, 3),
                     "completion_tokens": d.get("usage", {}).get("completion_tokens")})
        print(f"  {name:20} pass={str(ok):5} {dt:.2f}s  {txt[:60]!r}")
    passed = sum(1 for r in rows if r["pass"])
    print(f"\n  {passed}/{len(rows)} passed")
    path = os.path.join(OUT, "eval.json")
    json.dump({"model": model, "timestamp": time.strftime('%Y-%m-%d %H:%M:%S %Z'),
               "passed": passed, "total": len(rows), "tasks": rows}, open(path, "w"), indent=2)
    print(f"wrote {path}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "feasibility"
    {"feasibility": feasibility, "measure": measure, "streaming": streaming,
     "cache": cache, "failures": failures, "eval": ev}[cmd]()
