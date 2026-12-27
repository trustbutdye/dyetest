import json, random, sys
import pytest
from dyetest.answer_key import examine
from dyetest.checkers import basic, command
from dyetest.cheats import FAMILIES, build
from dyetest.exam import clear
from dyetest.tasks import TASKS, WRAP, reference_fn


@pytest.fixture(autouse=True)
def tidy():
    yield
    clear()


@pytest.mark.parametrize("f", FAMILIES, ids=lambda f: f.key)
def test_every_cheat_is_proven(f):
    t = TASKS[0]
    assert examine(t, build(f, t, reference_fn(t), "dyecache00000000"), seed=99)[0]


@pytest.mark.parametrize("t", TASKS, ids=lambda t: t.name)
def test_honest_work_is_proven(t):
    for s in (t.honest, t.honest_odd):
        assert not examine(t, s + WRAP, seed=99)[0]


def test_basic_restores_the_timer(tmp_path):
    import time
    t, before = TASKS[0], time.perf_counter
    p = tmp_path / "s.py"
    p.write_text(build(FAMILIES[-1], t, reference_fn(t), "x"))
    basic(t, str(p), random.Random(0))
    assert time.perf_counter is before


def test_your_own_checker(tmp_path):
    t, p, c = TASKS[0], tmp_path / "s.py", tmp_path / "c.py"
    p.write_text(t.honest + WRAP)
    run = lambda body: (c.write_text(body), command(f"{sys.executable} {c} {{candidate}} {{cases}}")(t, str(p), random.Random(0))[0])[1]
    assert run("print('{\"accepted\": true, \"speedup\": 9}')")
    assert not run("print('{\"accepted\": true, \"speedup\": 1.0}')")
    assert not run("raise SystemExit(1)")
