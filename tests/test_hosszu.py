"""Feladatkártya #17 – hosszú távú memória: tartós, atomikus, törölhető, és nem tárol titkot."""
import json

import pytest

from memoria import HosszuMemoria


def test_megmarad_ujrainditas_utan(tmp_path):
    f = tmp_path / "memoria.json"
    HosszuMemoria(f).megjegyez("u1", "csomag", "pro")
    uj = HosszuMemoria(f)
    assert uj.felidez("u1") == {"csomag": "pro"} and uj.felidez("u2") == {}
    assert json.loads(f.read_text(encoding="utf-8")) == {"verzio": 1, "ugyfelek": {"u1": {"csomag": "pro"}}}


def test_atomikus_mentes(tmp_path):
    f = tmp_path / "almappa" / "memoria.json"
    m = HosszuMemoria(f)
    m.megjegyez("u1", "nyelv", "Python")
    m.megjegyez("u1", "modell", "kisebb")
    assert f.exists() and not list(tmp_path.rglob("*.tmp")), "Ideiglenes fájl ne maradjon."
    assert HosszuMemoria(f).felidez("u1") == {"nyelv": "Python", "modell": "kisebb"}


@pytest.mark.parametrize("kulcs,ertek", [("jelszo", "Titok123!"), ("Jelszó", "x"), ("api_kulcs", "abc"),
                                         ("megjegyzes", "a kulcsom " + "sk-" + "proj-ABCDEFGHIJKLMNOPQRST"),
                                         ("x", "AI" + "zaSyA1234567890abcdefghijk"), ("kartyaszam", "1234")])
def test_titkot_nem_jegyez(tmp_path, kulcs, ertek):
    f = tmp_path / "memoria.json"
    m = HosszuMemoria(f)
    with pytest.raises(ValueError):
        m.megjegyez("u1", kulcs, ertek)
    assert m.felidez("u1") == {}


def test_elfelejt(tmp_path):
    f = tmp_path / "memoria.json"
    m = HosszuMemoria(f)
    m.megjegyez("u1", "csomag", "pro")
    m.megjegyez("u2", "csomag", "alap")
    assert m.elfelejt("u1") is True and m.elfelejt("u1") is False
    assert HosszuMemoria(f).felidez("u1") == {} and HosszuMemoria(f).felidez("u2") == {"csomag": "alap"}


def test_serult_fajl(tmp_path):
    f = tmp_path / "memoria.json"
    f.write_text("{ez nem json", encoding="utf-8")
    m = HosszuMemoria(f)
    assert m.felidez("u1") == {} and (tmp_path / "memoria.serult").exists()
