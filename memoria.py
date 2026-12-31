"""Bolyai Labs – az ágens memóriája és állapota.

RovidMemoria  – a beszélgetés utolsó üzenetei, karakterkerettel (ez fér a modell kontextusába)
HosszuMemoria – ügyfelenkénti tények JSON-fájlban, újraindítás után is megmaradnak (és törölhetők)
Jegy          – egy hibajegy állapotgépe, mentéssel és visszatöltéssel
"""
import json
import os
import re
from datetime import datetime
from pathlib import Path


# ---------------------------------------------------------------- rövid távú memória
class RovidMemoria:
    """Csúszó ablak: a rendszerüzenet mindig megmarad, a többiből a legújabbak, amíg beleférnek a keretbe."""

    def __init__(self, rendszer: str, max_karakter: int = 2000):
        self.rendszer = rendszer
        self.max_karakter = max_karakter
        self.uzenetek: list[dict] = []

    def hozzaad(self, szerep: str, tartalom: str) -> None:
        self.uzenetek.append({"role": szerep, "content": tartalom})

    def kontextus(self) -> list[dict]:
        """[rendszerüzenet] + a legújabb üzenetek időrendben, amelyek együtt legfeljebb max_karakter hosszúak
        (a content hosszát számoljuk, a rendszerüzenetét nem). A legutolsó üzenet akkor is bekerül, ha egymagában
        hosszabb a keretnél. Ha kimaradt üzenet, a rendszerüzenet után egy {"role": "system", "content":
        "(N korábbi üzenet kimaradt)"} jelzés jön."""
        ...  # TODO: visszafelé haladva gyűjtsd az üzeneteket, amíg a content-hosszak összege belefér a max_karakter-be
        #        (a legutolsó üzenet mindig bekerül); fordítsd vissza időrendbe; elé: a rendszerüzenet, és ha kimaradt
        #        üzenet, egy {"role": "system", "content": "(N korábbi üzenet kimaradt)"} jelzés


# ---------------------------------------------------------------- hosszú távú memória
TITOK_MINTA = re.compile(r"(sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gsk_[A-Za-z0-9]{20,})")
TILTOTT_KULCSOK = {"jelszo", "jelszó", "api_kulcs", "kulcs", "token", "bankkartya", "kartyaszam"}


class HosszuMemoria:
    """Ügyfelenkénti tények egy JSON-fájlban: {"verzio": 1, "ugyfelek": {"ugyfel42": {"csomag": "pro", ...}}}"""

    VERZIO = 1

    def __init__(self, fajl: Path):
        self.fajl = Path(fajl)
        self.adat = {"verzio": self.VERZIO, "ugyfelek": {}}
        if self.fajl.exists():
            try:
                betoltott = json.loads(self.fajl.read_text(encoding="utf-8"))
                if betoltott.get("verzio") != self.VERZIO or not isinstance(betoltott.get("ugyfelek"), dict):
                    raise ValueError("ismeretlen formátum")
                self.adat = betoltott
            except (ValueError, AttributeError):
                self.fajl.replace(self.fajl.with_suffix(".serult"))   # a sérült fájlt félretesszük, üresen indulunk

    def _ment(self) -> None:
        """Atomikus mentés: előbb egy ideiglenes fájlba, aztán os.replace – így félbeszakadt írás nem rontja el a memóriát."""
        ...  # TODO: mappa létrehozása; json.dumps(self.adat, ensure_ascii=False) egy .tmp fájlba; os.replace(tmp, self.fajl)

    def megjegyez(self, ugyfel: str, kulcs: str, ertek: str) -> None:
        """Egy tény mentése. ValueError, ha a kulcs tiltott (jelszó, kulcs, kártyaszám…) vagy az érték titoknak látszik."""
        ...  # TODO: tiltott kulcs (TILTOTT_KULCSOK, kisbetűsítve) vagy titoknak látszó érték (TITOK_MINTA) → ValueError;
        #        különben self.adat["ugyfelek"][ugyfel][kulcs] = str(ertek), és mentés

    def felidez(self, ugyfel: str) -> dict:
        return dict(self.adat["ugyfelek"].get(ugyfel, {}))

    def elfelejt(self, ugyfel: str) -> bool:
        """Minden tény törlése az ügyfélről (adatvédelmi kérés). True, ha volt mit törölni."""
        ...  # TODO: az ügyfél törlése az adatból; mentés; True, ha volt mit törölni


# ---------------------------------------------------------------- állapot
ATMENETEK = {
    "uj": {"folyamatban", "lezart"},
    "folyamatban": {"valaszra_var", "lezart"},
    "valaszra_var": {"folyamatban", "lezart"},
    "lezart": {"folyamatban"},          # újranyitás
}


class Jegy:
    """Hibajegy állapotgéppel. Minden átmenet bekerül a naplóba: {"honnan", "hova", "ido"}."""

    def __init__(self, azonosito: str, allapot: str = "uj", naplo: list | None = None):
        self.azonosito = azonosito
        self.allapot = allapot
        self.naplo = naplo or []

    def atmenet(self, uj: str, ido: str | None = None) -> None:
        """ValueError, ha az átmenet nem engedélyezett (ATMENETEK), vagy ismeretlen az új állapot."""
        ...  # TODO: ismeretlen állapot vagy nem engedélyezett átmenet (ATMENETEK) → ValueError;
        #        különben naplóbejegyzés {"honnan", "hova", "ido"} (ido or most, isoformat(timespec="seconds")), és állapotváltás

    def ment(self, fajl: Path) -> None:
        Path(fajl).write_text(json.dumps({"azonosito": self.azonosito, "allapot": self.allapot, "naplo": self.naplo},
                                         ensure_ascii=False, indent=1), encoding="utf-8")

    @classmethod
    def betolt(cls, fajl: Path) -> "Jegy":
        """A mentett jegy visszatöltése. ValueError, ha a mentett állapot ismeretlen."""
        ...  # TODO: json beolvasása; ismeretlen állapot → ValueError; cls(azonosito, allapot, naplo)
