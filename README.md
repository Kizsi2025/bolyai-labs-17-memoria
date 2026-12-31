# Bolyai Labs – 17. blokk: Ágens, aki emlékszik (memória és állapot)

## Feladatkártya #17 – Állapotkövető ágens

> Ügyfélszolgálati vezetőként szeretném, ha az asszisztens emlékezne a visszatérő ügyfelekre (milyen csomagjuk van, mi volt a gondjuk), követné a hibajegy állapotát akkor is, ha a program újraindul – de jelszót vagy kulcsot soha ne jegyezzen meg, és kérésre mindent töröljön.

| Fájl | Feladat |
| --- | --- |
| `memoria.py` | **a te részed:** `RovidMemoria.kontextus`, `HosszuMemoria._ment / megjegyez / elfelejt`, `Jegy.atmenet / betolt` |
| `ALLAPOT.md` | **a te részed:** a jegy állapotdiagramja (Mermaid) és a memóriaterv |
| `asszisztens.py` | kész: az asszisztens, amely a három memóriát használja (a 10. blokk JSON-kliensével) |

- [ ] saját repó ebből a sablonból (pl. `memoria-13b-07`, Public), klón, venv, `pip install -r requirements.txt`
- [ ] a TODO-k kitöltve, `python -m pytest` zöld helyben és az Actions fülön (**Feladatkártya 17**)
- [ ] ha van kulcsod: `python asszisztens.py ugyfel42` – mondd el a csomagodat, lépj ki (`/kilep`), indítsd újra: emlékszik? Próbáld ki a `/torles`-t is
- [ ] commitüzenet: `feat: állapotkövető asszisztens memóriával (feladatkártya #17)`, repólink a Teams-feladatba

**Érték:** 5 sprintpont. **Határidő:** a 2. óra vége.

## Háromféle emlékezet

| | Hol él? | Meddig? |
| --- | --- | --- |
| **Rövid távú** (`RovidMemoria`) | a modell kontextusában: rendszerüzenet + a legújabb üzenetek, karakterkerettel | a futás végéig |
| **Hosszú távú** (`HosszuMemoria`) | `adat/memoria.json`, ügyfelenként kulcs–érték tények | amíg az ügyfél nem kéri a törlést |
| **Állapot** (`Jegy`) | `adat/jegy_<ügyfél>.json`, állapotgép naplóval | a jegy lezárásáig |

Az `adat/` mappa a `.gitignore`-ban van: ügyféladat nem kerülhet a GitHubra.

## Indulás

```bash
git clone https://github.com/<felhasznalonev>/memoria-13b-07.git
cd memoria-13b-07
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```
