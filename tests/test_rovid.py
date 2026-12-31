"""Feladatkártya #17 – rövid távú memória: csúszó ablak karakterkerettel."""
from memoria import RovidMemoria


def memoria(keret, *tartalmak):
    m = RovidMemoria("RENDSZER", keret)
    for i, t in enumerate(tartalmak):
        m.hozzaad("user" if i % 2 == 0 else "assistant", t)
    return m


def test_minden_belefer():
    m = memoria(100, "a" * 10, "b" * 10, "c" * 10)
    assert m.kontextus() == [{"role": "system", "content": "RENDSZER"}, {"role": "user", "content": "a" * 10},
                             {"role": "assistant", "content": "b" * 10}, {"role": "user", "content": "c" * 10}]


def test_a_legujabbak_maradnak():
    m = memoria(25, "a" * 10, "b" * 10, "c" * 10, "d" * 10)
    k = m.kontextus()
    assert k[0] == {"role": "system", "content": "RENDSZER"}
    assert k[1] == {"role": "system", "content": "(2 korábbi üzenet kimaradt)"}
    assert [u["content"] for u in k[2:]] == ["c" * 10, "d" * 10]


def test_pontosan_a_keret():
    m = memoria(20, "a" * 10, "b" * 10, "c" * 10)
    assert [u["content"] for u in m.kontextus()[2:]] == ["b" * 10, "c" * 10]


def test_tul_hosszu_utolso_is_bekerul():
    m = memoria(5, "rovid", "x" * 50)
    k = m.kontextus()
    assert k[-1]["content"] == "x" * 50 and k[1]["content"] == "(1 korábbi üzenet kimaradt)" and len(k) == 3


def test_ures():
    assert RovidMemoria("R", 10).kontextus() == [{"role": "system", "content": "R"}]
