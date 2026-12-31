"""Feladatkártya #17 – a hibajegy állapotgépe, mentéssel."""
import json

import pytest

from memoria import ATMENETEK, Jegy


def test_engedelyezett_utvonal(tmp_path):
    j = Jegy("BL-1")
    for uj, ido in [("folyamatban", "T1"), ("valaszra_var", "T2"), ("folyamatban", "T3"), ("lezart", "T4")]:
        j.atmenet(uj, ido)
    assert j.allapot == "lezart"
    assert j.naplo[0] == {"honnan": "uj", "hova": "folyamatban", "ido": "T1"} and len(j.naplo) == 4


@pytest.mark.parametrize("honnan,hova", [("uj", "valaszra_var"), ("lezart", "valaszra_var"), ("uj", "uj"), ("uj", "torolve")])
def test_tiltott_atmenet(honnan, hova):
    j = Jegy("BL-1", honnan)
    with pytest.raises(ValueError):
        j.atmenet(hova)
    assert j.allapot == honnan and j.naplo == []


def test_ido_alapertelmezes():
    j = Jegy("BL-1")
    j.atmenet("folyamatban")
    assert len(j.naplo[0]["ido"]) == 19 and j.naplo[0]["ido"][10] == "T"


def test_mentes_es_folytatas(tmp_path):
    f = tmp_path / "jegy.json"
    j = Jegy("BL-7")
    j.atmenet("folyamatban", "T1")
    j.ment(f)
    vissza = Jegy.betolt(f)
    assert (vissza.azonosito, vissza.allapot, vissza.naplo) == ("BL-7", "folyamatban", j.naplo)
    vissza.atmenet("lezart", "T2")
    assert vissza.allapot == "lezart"
    f.write_text(json.dumps({"azonosito": "x", "allapot": "eltunt", "naplo": []}), encoding="utf-8")
    with pytest.raises(ValueError):
        Jegy.betolt(f)


def test_minden_allapot_elerheto():
    elerheto, sor = {"uj"}, ["uj"]
    while sor:
        for a in ATMENETEK[sor.pop()]:
            if a not in elerheto:
                elerheto.add(a); sor.append(a)
    assert elerheto == set(ATMENETEK)
