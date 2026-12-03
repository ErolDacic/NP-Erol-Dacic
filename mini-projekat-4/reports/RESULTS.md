# Rezultati mjerenja — Mini projekat 4

Datum (UTC): 2026-12-03T22:03:14.662865+00:00

Okruženje: `{'os': 'Windows-11-10.0.26100-SP0', 'python': '3.13.17', 'cpu_count': 4}`

## Metodologija

- Mjerenje: `time.perf_counter`, 5 ponavljanja, jedno zagrijavanje, medijana.
- Generisanje podataka nije uključeno u trajanje obračuna.
- Python i NumPy računaju nad identičnim generisanim nizovima; provjera je tačna jednakost cijelog broja centi.
- Dask rezultati se provjeravaju naspram NumPy-ja na svakoj veličini.

## Profilisanje i ubrzanje

Profilisanje (`cProfile`) referentne verzije: [profiling.txt](profiling.txt).

| Implementacija | Broj redova | Medijana (s) |
|---|---:|---:|
| Python petlja | 100,000 | 0.234745 |
| NumPy vektorizacija | 100,000 | 0.003369 |

**Izmjereno ubrzanje: 69.67×**. Uslov >= 5× je ostvaren.

## Skaliranje uz Dask

Veličina particije: 100,000 redova.

| Redova | NumPy medijana (s) | Dask medijana (s) | NumPy/Dask | Isti rezultat |
|---:|---:|---:|---:|---|
| 100,000 | 0.003262 | 0.042641 | 0.08× | Da |
| 500,000 | 0.020904 | 0.088136 | 0.24× | Da |
| 1,000,000 | 0.031815 | 0.120784 | 0.26× | Da |

![Stvarna mjerenja](benchmark.png)

## Zaključak

Vektorizacija uklanja Python petlju po pojedinačnoj rezervaciji i ovdje je ubrzanje izmjereno na istoj ulaznoj kolekciji.
Dask radi nad particijama i omogućava paralelizovanu, odloženu obradu, ali ima troškove raspoređivanja zadataka. Zato Dask ne mora biti brži od NumPy-ja na jednoj mašini; rezultati su prikazani bez uljepšavanja.
U realnom sistemu izbor pristupa zavisio bi od dostupne memorije, veličine podataka i organizacije skladištenja.

## Ograničenja

Podaci su deterministički sintetisani, nisu stvarne rezervacije. Nije mjereno učitavanje sa diska. Potrošnja memorije i performanse na drugoj opremi mogu se razlikovati.
