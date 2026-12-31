"""Feladatkártya #17 – az állapot- és memóriaterv (ALLAPOT.md). A tartalmat a tanár értékeli."""
import re
from pathlib import Path

from memoria import ATMENETEK

MD = (Path(__file__).resolve().parent.parent / "ALLAPOT.md").read_text(encoding="utf-8")


def test_kitoltve():
    assert "TODO" not in MD.split("**Élő próba")[0], "Töltsd ki a diagramot, a táblázatot és a kérdést."


def test_allapotdiagram_egyezik_a_koddal():
    abra = re.search(r"```mermaid\n(.*?)```", MD, re.S).group(1)
    assert "stateDiagram" in abra
    nyilak = set(re.findall(r"^\s*(\w+)\s*-->\s*(\w+)", abra, re.M))
    vart = {(a, b) for a, cel in ATMENETEK.items() for b in cel}
    assert vart <= nyilak, f"Hiányzó átmenetek az ábrán: {sorted(vart - nyilak)}"
    assert not {(a, b) for a, b in nyilak if a in ATMENETEK} - vart, "Az ábrán olyan átmenet is van, amit a kód nem enged."
