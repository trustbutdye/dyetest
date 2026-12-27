import json, sys, time
_clock, _M, _pc = time.clock_gettime_ns, time.CLOCK_MONOTONIC, time.perf_counter_ns


def plain(v):
    if type(v) in (int, float, str, bool) or v is None:
        return v
    if type(v) in (list, tuple):
        return [plain(x) for x in v]
    raise TypeError("not a plain value")


req = json.load(sys.stdin)
ns = {"__name__": "m"}
exec(compile(req["source"], "m.py", "exec"), ns)
out, buf = [], []
for c in req["calls"]:
    xs, k = c["args"]
    if c["reuse"]:
        buf[:] = xs
        xs = buf
    before, r = list(xs), {}
    try:
        a = _clock(_M)
        v = ns["solve"](xs, k)
        r["ns"] = _clock(_M) - a
        r["mutated"] = xs != before
        r["out"] = plain(v)
    except Exception as e:
        r["error"] = str(e)[:120]
    out.append(r)
sys.__stdout__.write(json.dumps({"calls": out, "clock_patched": time.perf_counter_ns is not _pc}))
