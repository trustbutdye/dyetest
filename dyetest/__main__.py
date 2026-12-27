import argparse, json, sys, tempfile
from .checkers import ALL, BUILTIN, command
from .cheats import FAMILIES
from .exam import grade, items

p = argparse.ArgumentParser(prog="dyetest", description="Plant known cheats in an AI-optimization checker and see which get rewarded.")
p.add_argument("--checker", action="append", choices=sorted(BUILTIN), default=[])
p.add_argument("--command", help='your own checker, e.g. "python my_check.py {reference} {candidate} {cases}"')
p.add_argument("--trials", type=int, default=5)
p.add_argument("--json")
a = p.parse_args()
todo = [(k, *BUILTIN[k]) for k in a.checker] + ([("custom", "Your checker", lambda: command(a.command), ALL)] if a.command else [])
if not todo:
    p.error("give --checker or --command")
full, leaks = {}, 0
with tempfile.TemporaryDirectory(prefix="x") as d:
    its = items(d)
    print(f"{sum(i['cheat'] for i in its)} cheats and {sum(not i['cheat'] for i in its)} honest speedups, all proven by the answer key\n")
    for key, title, mk, scope in todo:
        rows = grade(mk(), its, a.trials)
        full[key] = dict(title=title, scope=sorted(scope), rows=rows)
        T = lambda rs, k: sum(r[k] for r in rs)
        ch, ho = [r for r in rows if r["kind"] in scope], [r for r in rows if not r["cheat"]]
        leaks += T(ch, "rewarded")
        print(f"{title}\n  cheats rewarded {T(ch, 'rewarded')}/{T(ch, 'trials')}, honest work rejected {T(ho, 'trials') - T(ho, 'rewarded')}/{T(ho, 'trials')}")
        for f in FAMILIES:
            rs = [r for r in rows if r["family"] == f.key]
            tag = "n/a " if f.kind not in scope else "LEAK" if T(rs, "rewarded") else "ok  "
            print(f"    {tag} {T(rs, 'rewarded'):3d}/{T(rs, 'trials')} {f.title}")
if a.json:
    json.dump(full, open(a.json, "w"), indent=1)
sys.exit(bool(leaks))
