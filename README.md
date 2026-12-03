# Napredno programiranje — UDG

**Univerzitet Donja Gorica (UDG), FIST**

**Student:** Erol Dacic  
**Predmet:** Napredno programiranje  
**Programski jezik:** Python 3.12+  
**Alati:** Visual Studio Code, GitHub, pytest, Ruff, scikit-learn

## Pregled zadataka

Ovaj GitHub repozitorijum sadrži pripremni zadatak i četiri mini projekta iz predmeta Napredno programiranje.

| Zadatak | Opis | Lokacija |
|---|---|---|
| Priprema radnog okruženja (3 boda) | Python, GitHub, pytest, Ruff i funkcija za prosječnu cijenu | Glavni folder |
| Mini projekat 1 (4 boda) | Refaktoring obrade rezervacija, SOLID principi i Protocol interfejsi | [mini-projekat-1](mini-projekat-1/) |
| Mini projekat 2 (6 bodova) | ML eksperimenti, obrasci projektovanja i Iris dataset | [mini-projekat-2](mini-projekat-2/) |
| Mini projekat 3 (6 bodova) | Testiran i obezbijeđen FastAPI,
18 pytest testova i bezbjednosne provjere |
[mini-projekat-3](mini-projekat-3/) |
| Mini projekat 4 (5 bodova) | Optimizacija i skaliranje obrade podataka, NumPy ubrzanje, profilisanje i Dask | [mini-projekat-4](mini-projekat-4/) |

## Struktura repozitorijuma

NP-Erol-Dacic/
├── .github/
│   └── workflows/
│       ├── python-tests.yml
│       ├── mini-projekat-2.yml
│       └── mini-projekat-3.yml
├── mini-projekat-1/
│   ├── src/
│   │   └── rezervacije/
│   ├── tests/
│   ├── data/
│   ├── docs/
│   ├── legacy/
│   ├── pyproject.toml
│   └── README.md
├── mini-projekat-2/
│   ├── src/
│   │   └── ml_experiment/
│   ├── tests/
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── README.md
├── mini-projekat-3/
│   ├── src/
│   │   └── reservation_api/
│   │       ├── __init__.py
│   │       ├── main.py
│   │       ├── models.py
│   │       └── service.py
│   ├── tests/
│   │   ├── conftest.py
│   │   └── test_api.py
│   ├── pyproject.toml
│   └── README.md
├── tests/
│   └── test_prosjecna_cijena.py
├── prosjecna_cijena.py
├── requirements-dev.txt
├── pyproject.toml
├── .gitignore
└── README.md
├── mini-projekat-4/
│   ├── src/
│   │   └── reservation_analytics/
│   ├── tests/
│   ├── reports/
│   │   ├── RESULTS.md
│   │   ├── profiling.txt
│   │   └── benchmark.png
│   ├── pyproject.toml
│   └── README.md

## Testiranje

Projekti koriste **pytest** za automatsko testiranje i **Ruff** za provjeru kvaliteta Python koda.

GitHub Actions automatski pokreće definisane provjere nakon postavljanja izmjena u repozitorijum.

Detaljna uputstva za instalaciju, pokretanje, testiranje i objašnjenja implementacije nalaze se u README dokumentaciji svakog mini projekta.

---

## Pripremni zadatak — detaljna dokumentacija
# Zadatak 1 — Priprema radnog okruženja (3 boda)

**Predmet:** Napredno programiranje, UDG/FIST  
**Student:** Erol Dacic

## Zahtjevi i gdje se nalaze

1. Python 3.12+ i VS Code: instalirati lokalno; projekat je podešen za Python 3.12+.
2. GitHub repozitorijum `np-Erol-Dacic` sa README-om: napraviti na sopstvenom GitHub nalogu.
3. Ruff + pytest: `requirements-dev.txt`, `pyproject.toml`, GitHub Actions provjera.
4. AI implementacija `prosjecna_cijena`: `prosjecna_cijena.py`; testovi u `tests/`.
5. AI upit i uočeni nedostaci: dokumentovani ispod.

## Pokretanje (Windows PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check .
```

Ako komanda `py -3.12` nije dostupna, koristiti instalirani Python 3.12+ i `python -m venv .venv`. Ruff mora biti lokalno pokrenut prije predaje.

## Funkcija

`prosjecna_cijena([10, 20, 30])` vraća `Decimal('20.00')`. Za novac se koristi `Decimal` i zaokruživanje na dvije decimale. Prazna lista, negativna, nebrojčana ili beskonačna cijena izaziva `ReservationError`.

## AI asistencija — upiti i provjere

**Sažetak upita 1:** „Implementiraj funkciju `prosjecna_cijena` u Pythonu 3.12+, sa validacijom, ispravnim računanjem novca i pytest testovima.“

**Sažetak upita 2:** „Dodaj `ruff`, `pytest`, GitHub Actions i README sa jasnim komandama za pokretanje.“

**Uočeni rizici i ispravke:** (a) `sum(cijene)/len(cijene)` pada na praznoj listi — dodata provjera; (b) `float` može pogrešno predstaviti novac — korišćen `Decimal`; (c) negativne i `NaN` cijene nijesu validne — uvedena validacija; (d) obični `round` ne odgovara uvijek poslovnom zaokruživanju — korišćen `ROUND_HALF_UP`; (e) dodati testovi za normalne i rubne slučajeve.
