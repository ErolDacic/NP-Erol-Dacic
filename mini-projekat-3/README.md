# Mini projekat 3 — Testiran i obezbijeđen API (6 bodova)

**Predmet:** Napredno programiranje, UDG / FIST  
**Student:** Erol Dacić  
**Repozitorijum:** https://github.com/ErolDacic/NP-Erol-Dacic  
**Tehnologije:** FastAPI, Pydantic, pytest, Ruff, mypy, Bandit, pip-audit, GitHub Actions

## 1. Zahtjevi zadatka

| Zahtjev sa slajda | Rješenje |
|---|---|
| API iz 5. nedjelje ili novi API sa dva endpointa | Novi FastAPI API sa tačno dvije poslovne rute |
| Najmanje 8 pytest testova, uključujući greške i granične slučajeve | 18 testova u `tests/test_api.py` |
| GitHub Actions: Ruff, mypy, pytest | `.github/workflows/mini-projekat-3.yml` u korijenu repozitorijuma |
| Bandit i pip-audit | Posebni CI koraci za statičku analizu i zavisnosti |
| Najmanje tri rizika i mjere | Poglavlje 7 |

## 2. API opis

API ne rezerviše stvarnu sobu; demonstrira provjeru zahtjeva i računanje informativne cijene bez čuvanja ličnih podataka.

- `POST /reservations/validate` provjerava datume, broj noćenja, broj gostiju i kapacitet kategorije sobe.
- `POST /reservations/quote` radi iste provjere i računa cijenu smještaja u eurima.

Ulaz za obje rute:

```json
{
  "check_in": "2030-06-01",
  "check_out": "2030-06-04",
  "guests": 2,
  "room_type": "standard"
}
```

Odgovor na `/reservations/validate`:

```json
{"valid": true, "nights": 3, "room_type": "standard", "guests": 2}
```

Odgovor na `/reservations/quote`:

```json
{
  "valid": true,
  "nights": 3,
  "room_type": "standard",
  "guests": 2,
  "nightly_rate_eur": "75.00",
  "extra_guest_fee_per_night_eur": "0.00",
  "total_eur": "225.00",
  "currency": "EUR"
}
```

**Pravila:** Standard 75 EUR (najviše 2 gosta), Deluxe 110 EUR (najviše 3), Suite 160 EUR (najviše 4). Preko dva gosta dodaje se 15 EUR po noćenju. Boravak traje između 1 i 30 noći. Za neispravan zahtjev API vraća HTTP 422. Cijene su demonstracione, nisu stvarne cijene hotela.

## 3. Pokretanje u VS Code-u (Windows PowerShell)

Prvo otvoriti **glavni** GitHub repozitorijum `NP-Erol-Dacic` u VS Code-u, zatim terminal:

```powershell
cd mini-projekat-3
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Start API servera:

```powershell
python -m uvicorn reservation_api.main:app --reload
```

Otvoriti `http://127.0.0.1:8000/docs` i pozvati oba endpointa preko interaktivnog Swagger UI-ja. `/docs` i `/openapi.json` su FastAPI dokumentacione rute, a ne dodatni poslovni endpointi.

## 4. Lokalno testiranje

Iz foldera `mini-projekat-3`:

```powershell
python -m ruff check .
python -m mypy src
python -m pytest -v
python -m bandit -r src -ll
python -m pip_audit --skip-editable
```

**Napomena:** `pip-audit --skip-editable` provjerava instalirane zavisnosti u trenutnom Python okruženju, preskačući lokalni projekat instaliran u editable režimu. Koristiti namenski `.venv` za ovaj projekat. Ne treba tvrditi da je audit prošao dok se komanda zaista ne izvrši. Rezultate evidentirati u tabeli ispod.

| Provjera | Lokalno | GitHub Actions |
|---|---|---|
| Ruff | Pokrenuti | Provjeriti |
| mypy | Pokrenuti | Provjeriti |
| pytest | Pokrenuti | Provjeriti |
| Bandit | Pokrenuti | Provjeriti |
| pip-audit | Pokrenuti | Provjeriti |

## 5. Testni slučajevi

`tests/test_api.py` sadrži 18 testova: ispravna validacija, ispravno formiranje cijene, doplata za gosta, datum odlaska jednak/dan prije dolaska, boravak preko granice, prekoračenje kapaciteta, nepoznata soba, negativan i tekstualni broj gostiju, nemoguć datum, dodatna polja, nedostajuća polja, pogrešna HTTP metoda, nepostojeća ruta, 1 noć, 30 noći i suite sa 4 gosta. Ovi testovi pokrivaju normalne, neispravne i granične slučajeve.

## 6. Struktura

```text
NP-Erol-Dacic/
├── .github/workflows/mini-projekat-3.yml
└── mini-projekat-3/
    ├── src/reservation_api/
    │   ├── __init__.py
    │   ├── models.py
    │   ├── service.py
    │   └── main.py
    ├── tests/
    │   ├── conftest.py
    │   └── test_api.py
    ├── pyproject.toml
    ├── .gitignore
    └── README.md
```

## 7. Bezbjednosni pregled: rizici i mjere smanjenja

| Rizik | Mjera |
|---|---|
| Nevalidni ulazi (negativni gosti, pogrešni datumi, neočekivana polja) | Stroga Pydantic validacija; `extra='forbid'`; ograničenje `1..4` gosta; trajanje `1..30` noći; testovi za 422 odgovore. |
| Netačni novčani obračuni pri `float` aritmetici | `Decimal` sa eksplicitnim novčanim iznosima i testovima tačnog računa. |
| Poznate ranjivosti u zavisnostima | `pip-audit` u CI-u i lokalno; ažurirati ranjive pakete, ponoviti testove i zapisati rezultate. |
| Nesigurni Python obrasci | `bandit -r src -ll`, Ruff i mypy u CI-u; ne koristi se `eval`, shell ni pristup korisničkim fajlovima. |
| Zloupotreba javnog API-ja (previše zahtjeva) | Za stvarnu produkciju potrebno dodati rate limiting, autorizaciju i nadzor; ovaj projekat je demonstracioni i ne čuva korisničke podatke. |

### Nalazi i ispravke

Prilikom lokalnog testiranja upisati stvarni rezultat `bandit` i `pip-audit` provjera. Ukoliko alat pronađe nalaz, ažurirati kod ili zavisnost, ponoviti provjere i evidentirati datum, nalaz i ispravku. **Ne prijavljivati neizvršenu provjeru kao uspješnu.**

## 8. AI asistencija

ChatGPT je korišćen za početnu strukturu servisa, definisanje validacije, pisanje testova, GitHub Actions konfiguracije i README dokumentacije. Predložena rješenja treba provjeriti lokalnim pokretanjem i alatima za analizu. Student treba da razumije implementaciju i umije da objasni svrhu i ograničenja svakog endpointa.

## 9. Predaja

Predaje se link do zajedničkog GitHub repozitorijuma: https://github.com/ErolDacic/NP-Erol-Dacic . Prije predaje provjeriti da se `mini-projekat-3` nalazi u korijenu i da posljednji GitHub Actions run za **Mini projekat 3** ima zelenu oznaku. Ne slati `.venv` ni lokalne cache foldere.
