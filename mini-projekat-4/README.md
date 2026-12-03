# Mini projekat 4 — Optimizacija i skaliranje

**Predmet:** Napredno programiranje, Univerzitet Donja Gorica (UDG)

**Student:** Erol Dacić

## Zadatak i cilj

Cilj je izmjeriti usko grlo u obračunu ukupnog prihoda iz sintetičkih hotelskih rezervacija, zatim ubrzati isti obračun upotrebom NumPy-ja i pokazati skaliranje na većim skupovima uz Dask. Rezultat se čuva kao **cijeli broj centi**, čime je omogućeno poređenje bez grešaka zaokruživanja.

Formula po rezervaciji je:

```
bruto = (cijena_noćenja + 2500 * (broj_gostiju - 1)) * broj_noćenja
neto = bruto - (bruto * popust_u_procentima // 100)
ukupan_prihod = suma(neto)
```

Svi ulazni podaci su deterministički generisani i anonimni; nijesu preuzeti iz stvarnog hotelskog sistema.

## Povezanost sa zahtjevima

| Zahtjev | Lokacija |
|---|---|
| Spora funkcija/pipeline | `src/reservation_analytics/analytics.py`, `revenue_python` |
| Profilisanje i usko grlo | `benchmark.py` generiše `reports/profiling.txt` |
| NumPy optimizacija ≥5× | `revenue_numpy`, mjeri se realno; prag nije unaprijed garantovan |
| Dask skaliranje | `revenue_dask`, mjerenja za više veličina |
| Tabela, grafik, zaključak | automatski generisani `reports/RESULTS.md`, `benchmark.png` |
| AI upiti i provjere | poglavlje 'Upotreba AI alata' u nastavku |

## 1. Preuzimanje i instalacija (Windows / VS Code)

Ako već postoji zajednički repozitorijum, u VS Code-u otvori njegov glavni folder i u PowerShell terminalu pređi u `mini-projekat-4`:

```powershell
cd C:\Users\EDAC\Downloads\NP-Erol-Dacic-rad\mini-projekat-4
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Ako je računar drugi, putanju prilagodi mjestu na kojem je kloniran repozitorijum.

## 2. Funkcionalni testovi i provjera koda

```powershell
python -m pytest -v
python -m ruff check .
```

Testovi porede rezultate Python, NumPy i Dask implementacija (uključujući male i granične slučajeve). Provjere nisu mjerenje performansi i ne dokazuju ubrzanje.

## 3. Stvarna mjerenja i automatski izvještaj

```powershell
python -m reservation_analytics.benchmark --rows 100000 --sizes 100000 500000 1000000 --repeat 5
```

Ova naredba generiše stvarne podatke **na računaru na kojem je pokrenuta**, uz isti seed za ponovljivost, i kreira:

```text
reports/
├── RESULTS.md          # tabela ubrzanja, skaliranje i zaključak
├── benchmark.png       # grafik na osnovu stvarnih vremena
├── profiling.txt       # cProfile prikaz najsporijih poziva
├── measurements.json   # potpuni rezultati i informacije o okruženju
└── measurements.csv    # skaliranje, pogodno za dalje analize
```

**Obavezno prije predaje:** Pokrenuti benchmark u svom okruženju, pregledati rezultate, pa zajedno sa kodom postaviti `reports/` na GitHub. U repozitorijumu je po početnoj isporuci samo ovaj README i prazna mapa `reports/` (putem `.gitkeep`); mjerenja se ne izmišljaju i nijesu unaprijed upisana. Rezultat mora biti najmanje **5×** brži za NumPy u odnosu na referentnu Python verziju; ako nije, ponoviti mjerenje na mirnom sistemu i istražiti uzrok, ali ne mijenjati rezultate ručno.

Nakon lokalnog mjerenja rezultati su dostupni ovdje: **[Izvještaj o ubrzanju i skaliranju](reports/RESULTS.md)**.

## 4. Metodologija i tumačenje

- `cProfile` identifikuje vrijeme potrošeno u referentnoj implementaciji.
- `time.perf_counter()` mjeri ponovljena izvršavanja; koriste se medijane 5 mjerenja nakon jednog zagrijavanja.
- Generisanje podataka nije uključeno u mjerenje funkcije (oba algoritma dobijaju iste ulaze).
- Funkcije vraćaju identičan zbir u centima; poređenje se automatski izvršava prije mjerenja.
- Dask koristi iste numeričke operacije nad particijama, ali se vrijeme stvaranja Dask grafa i izvršavanja obračuna mjeri zajedno.
- Dask se može pokazati sporijim od NumPy-ja na jednom računaru zbog troška raspoređivanja zadataka; to je legitimno mjerenje, a ne greška.
- Vrijeme učitavanja sa diska i potrošnja RAM-a nijesu obuhvaćeni benchmarkom.

## 5. Struktura i pokretanje

```text
mini-projekat-4/
├── src/reservation_analytics/
│   ├── __init__.py
│   ├── data.py
│   ├── analytics.py
│   └── benchmark.py
├── tests/test_analytics.py
├── reports/
├── pyproject.toml
└── README.md
```

GitHub Actions pokreće Ruff i pytest na svakom push-u koji utiče na ovaj mini projekat. Benchmark se namjerno pokreće lokalno: CI mašine nijesu stalna oprema i mogu dati promjenljive rezultate.

## 6. Upotreba AI alata

Za izradu korišćen je ChatGPT kao pomoć u planiranju strukture, formulisanju referentne i vektorizovane implementacije, pripremi testova i predlošku izvještaja. Konkretni primjeri upita korišćeni tokom rada:

1. „Kako dokazati ubrzanje od najmanje 5× poređenjem Python petlje i NumPy vektorizacije uz jednak rezultat?“
2. „Kako organizovati Dask particije i izmjeriti skaliranje nad većim skupovima podataka?“
3. „Kako generisati cProfile, ponovljena mjerenja, tabelu i grafik iz stvarnih benchmark rezultata?“

Provjere generisanih djelova: nezavisni pytest testovi, poređenje identičnih zbirova u centima i lokalni benchmark prije predaje. Odgovornost za razumijevanje i provjeru koda preuzima student koji ga predaje. Mjerenja i zaključci moraju se zasnivati na stvarnim lokalnim rezultatima.

## 7. Izvori

- [NumPy](https://numpy.org/doc/stable/)
- [Dask — Best Practices](https://docs.dask.org/en/stable/best-practices.html)
- [Python cProfile](https://docs.python.org/3/library/profile.html)
