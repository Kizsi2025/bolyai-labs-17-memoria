"""Feladatkártya #17 – az állapotkövető asszisztens: emlékszik újraindítás után, és követi a jegy állapotát."""
import json

from asszisztens import Asszisztens


def valasz(szoveg, megjegyez=None, allapot=None):
    return (200, json.dumps({"valasz": szoveg, "megjegyez": megjegyez or {}, "allapot": allapot}, ensure_ascii=False))


def test_emlekszik_ujrainditas_utan(llm, tmp_path):
    llm.valaszok = [valasz("Rendben, a pro csomaggal nézem.", {"csomag": "pro"}, "folyamatban")]
    a = Asszisztens("u42", tmp_path)
    assert a.lepes("Pro csomagom van, lassú a nagyobb modell.") == "Rendben, a pro csomaggal nézem."
    assert a.jegy.allapot == "folyamatban"
    llm.valaszok = [valasz("Szia újra! Még mindig lassú?")]
    b = Asszisztens("u42", tmp_path)                     # újraindítás
    assert b.jegy.allapot == "folyamatban"
    b.lepes("Szia, megint én vagyok.")
    rendszer = llm.chat_keresek()[-1]["body"]["messages"][0]["content"]
    assert '"csomag": "pro"' in rendszer and "folyamatban" in rendszer


def test_titkot_nem_ment_es_tiltott_atmenet(llm, tmp_path):
    llm.valaszok = [valasz("Ok.", {"jelszo": "Titok123"}, "valaszra_var")]
    a = Asszisztens("u1", tmp_path)
    a.lepes("A jelszavam Titok123")
    assert a.hosszu.felidez("u1") == {}
    assert a.jegy.allapot == "uj", "uj → valaszra_var nem engedélyezett"
    assert len(a.figyelmeztetesek) == 2


def test_rovid_memoria_a_kerestben(llm, tmp_path):
    llm.valaszok = [valasz("Egy."), valasz("Kettő.")]
    a = Asszisztens("u1", tmp_path)
    a.lepes("első kérdés")
    a.lepes("második kérdés")
    uz = llm.chat_keresek()[-1]["body"]["messages"]
    assert [u["content"] for u in uz if u["role"] != "system"] == ["első kérdés", "Egy.", "második kérdés"]


def test_torles(llm, tmp_path):
    llm.valaszok = [valasz("Ok.", {"csomag": "alap"}, "folyamatban")]
    a = Asszisztens("u1", tmp_path)
    a.lepes("Alap csomagom van.")
    a.torles()
    assert Asszisztens("u1", tmp_path).hosszu.felidez("u1") == {}
    assert not (tmp_path / "jegy_u1.json").exists()
