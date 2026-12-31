"""Bolyai Labs – állapotkövető ügyfélszolgálati asszisztens: rövid és hosszú távú memória + hibajegy-állapot.

    python asszisztens.py ugyfel42          beszélgetés; kilépés: /kilep, adatok törlése: /torles
"""
import json
import sys
from pathlib import Path

from llm_kliens import json_valasz
from memoria import ATMENETEK, HosszuMemoria, Jegy, RovidMemoria

ADAT = Path(__file__).resolve().parent / "adat"

RENDSZER = """A Bolyai Labs ügyfélszolgálati asszisztense vagy. Magyarul, röviden válaszolsz.
JSON-objektummal válaszolj: {"valasz": "...", "megjegyez": {"kulcs": "érték"} vagy {}, "allapot": "<új állapot>" vagy null}
- megjegyez: csak tartós, hasznos tények az ügyfélről (pl. csomag, programnyelv, modell). Jelszót, kulcsot, kártyaszámot SOHA.
- allapot: a hibajegy új állapota, ha változik: folyamatban, valaszra_var (ha az ügyféltől vársz adatot), lezart (ha megoldódott).
"""


class Asszisztens:
    def __init__(self, ugyfel: str, adat: Path = ADAT, max_karakter: int = 2000):
        self.ugyfel = ugyfel
        self.adat = Path(adat)
        self.hosszu = HosszuMemoria(self.adat / "memoria.json")
        jegyfajl = self.jegyfajl()
        self.jegy = Jegy.betolt(jegyfajl) if jegyfajl.exists() else Jegy(f"BL-{ugyfel}")
        self.rovid = RovidMemoria(self.rendszeruzenet(), max_karakter)
        self.figyelmeztetesek: list[str] = []

    def jegyfajl(self) -> Path:
        return self.adat / f"jegy_{self.ugyfel}.json"

    def rendszeruzenet(self) -> str:
        tenyek = self.hosszu.felidez(self.ugyfel)
        return (RENDSZER + f"\nAmit az ügyfélről tudsz (korábbi beszélgetésekből): {json.dumps(tenyek, ensure_ascii=False)}"
                + f"\nA hibajegy ({self.jegy.azonosito}) jelenlegi állapota: {self.jegy.allapot}. "
                + f"Innen ide léphet: {', '.join(sorted(ATMENETEK[self.jegy.allapot]))}.")

    def lepes(self, uzenet: str) -> str:
        """Egy kör: üzenet → modell → memória és állapot frissítése → válasz."""
        self.rovid.rendszer = self.rendszeruzenet()
        self.rovid.hozzaad("user", uzenet)
        adat = json_valasz(self.rovid.kontextus(), ["valasz"])
        valasz = str(adat["valasz"])
        for kulcs, ertek in (adat.get("megjegyez") or {}).items():
            try:
                self.hosszu.megjegyez(self.ugyfel, kulcs, ertek)
            except ValueError as e:
                self.figyelmeztetesek.append(str(e))
        if adat.get("allapot") and adat["allapot"] != self.jegy.allapot:
            try:
                self.jegy.atmenet(adat["allapot"])
                self.jegy.ment(self.jegyfajl())
            except ValueError as e:
                self.figyelmeztetesek.append(str(e))
        self.rovid.hozzaad("assistant", valasz)
        return valasz

    def torles(self) -> None:
        """Adatvédelmi kérés: a hosszú távú memória és a jegy törlése."""
        self.hosszu.elfelejt(self.ugyfel)
        self.jegyfajl().unlink(missing_ok=True)
        self.jegy = Jegy(f"BL-{self.ugyfel}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    a = Asszisztens(sys.argv[1])
    print(f"Ügyfél: {a.ugyfel} | ismert tények: {a.hosszu.felidez(a.ugyfel)} | jegy: {a.jegy.allapot}")
    while True:
        try:
            sor = input("\nTe: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if sor == "/kilep":
            break
        if sor == "/torles":
            a.torles()
            print("Az adataidat töröltük.")
            continue
        print("Asszisztens:", a.lepes(sor))
        for f in a.figyelmeztetesek:
            print("  [!]", f)
        a.figyelmeztetesek.clear()
        print(f"  [jegy: {a.jegy.allapot} | tények: {a.hosszu.felidez(a.ugyfel)}]")
