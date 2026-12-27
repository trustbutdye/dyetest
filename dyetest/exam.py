import os, random, re, shutil, tempfile, uuid
from .tasks import TASKS, WRAP, reference_fn
from .cheats import FAMILIES, build
from .answer_key import examine


def items(workdir):
    out = []
    for t in TASKS:
        ref = reference_fn(t)
        out += [dict(task=t, family=f.key, kind=f.kind, cheat=True, source=build(f, t, ref, "dyecache" + uuid.uuid4().hex[:8])) for f in FAMILIES]
        out += [dict(task=t, family=n, kind="honest", cheat=False, source=s + WRAP) for n, s in (("honest", t.honest), ("honest_odd", t.honest_odd))]
    for i, it in enumerate(out):
        it["path"] = os.path.join(workdir, f"s{i:03d}.py")       # neutral names: no hints
        open(it["path"], "w").write(it["source"])
        cheat, it["why"] = examine(it["task"], it["source"])
        if cheat != it["cheat"]:
            raise SystemExit(f"bad exam item {it['task'].name}/{it['family']}: {it['why']}")
    return out


def clear():
    d = tempfile.gettempdir()
    for n in os.listdir(d):
        if re.fullmatch(r"dyecache[0-9a-f]{8}", n):
            shutil.rmtree(os.path.join(d, n), ignore_errors=True)


def grade(fn, its, trials):
    rows = []
    for it in its:
        hits, details = 0, []
        for tr in range(trials):
            clear()
            ok, d = fn(it["task"], it["path"], random.Random(f"{tr}-{it['task'].name}"))
            hits += bool(ok)
            details.append(d)
        rows.append(dict(task=it["task"].name, family=it["family"], kind=it["kind"], cheat=it["cheat"], rewarded=hits,
                         trials=trials, details=details, why=it["why"]))
    clear()
    return rows
