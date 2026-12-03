"""Reproduktivni benchmark: profil, mjerenja, izvještaj i grafik."""

import argparse
import cProfile
import csv
import io
import json
import os
import platform
import pstats
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path

from .analytics import revenue_dask, revenue_numpy, revenue_python
from .data import generate_reservations


def measure(function, repeat: int) -> dict[str, object]:
    """Zagrijavanje, ponavljanja i medijana; priprema podataka je izvan mjerenja."""
    function()
    timings = []
    for _ in range(repeat):
        start = time.perf_counter()
        function()
        timings.append(time.perf_counter() - start)
    return {"median_s": statistics.median(timings), "samples_s": timings}


def run_benchmark(rows: int, sizes: list[int], repeat: int, chunk_size: int, out: Path) -> dict[str, object]:
    if rows < 100 or repeat < 2 or not sizes or any(n < 100 for n in sizes):
        raise ValueError("rows >= 100, repeat >= 2, sve sizes >= 100")
    out.mkdir(parents=True, exist_ok=True)
    small = generate_reservations(rows)
    profile = cProfile.Profile()
    profile.enable()
    reference = revenue_python(small)
    profile.disable()
    stream = io.StringIO()
    pstats.Stats(profile, stream=stream).sort_stats("cumulative").print_stats(20)
    (out / "profiling.txt").write_text(stream.getvalue(), encoding="utf-8")

    np_result = revenue_numpy(small)
    if reference != np_result:
        raise AssertionError("NumPy i Python ne daju identičan rezultat")
    python_time = measure(lambda: revenue_python(small), repeat)
    numpy_time = measure(lambda: revenue_numpy(small), repeat)
    py_s = float(python_time["median_s"])
    np_s = float(numpy_time["median_s"])
    speedup = py_s / np_s if np_s > 0 else float("inf")

    scaling = []
    for count in sizes:
        large = generate_reservations(count)
        expected = revenue_numpy(large)
        actual = revenue_dask(large, chunk_size=chunk_size)
        if expected != actual:
            raise AssertionError(f"Dask nije dao identičan rezultat za n={count}")
        numpy_large = measure(lambda: revenue_numpy(large), repeat)
        dask_large = measure(lambda: revenue_dask(large, chunk_size=chunk_size), repeat)
        scaling.append({
            "rows": count,
            "numpy_median_s": numpy_large["median_s"],
            "dask_median_s": dask_large["median_s"],
            "numpy_samples_s": numpy_large["samples_s"],
            "dask_samples_s": dask_large["samples_s"],
            "dask_vs_numpy_ratio": float(numpy_large["median_s"]) / float(dask_large["median_s"]),
            "matching_result": True,
        })
        

    report: dict[str, object] = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "machine": {"os": platform.platform(), "python": platform.python_version(), "cpu_count": os.cpu_count()},
        "methodology": {"repeat": repeat, "warmup": 1, "clock": "perf_counter", "statistic": "median", "data_generation_timed": False},
        "optimization": {"rows": rows, "python": python_time, "numpy": numpy_time, "speedup": speedup, "matching_result": True},
        "scaling": scaling,
        "chunk_size": chunk_size,
    }
    (out / "measurements.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out / "measurements.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["rows", "numpy_median_s", "dask_median_s", "numpy_over_dask"])
        for entry in scaling:
            writer.writerow([entry["rows"], entry["numpy_median_s"], entry["dask_median_s"], entry["dask_vs_numpy_ratio"]])
    create_report(report, out)
    create_graph(report, out)
    return report


def create_report(report: dict[str, object], out: Path) -> None:
    opt = report["optimization"]
    scaling = report["scaling"]
    assert isinstance(opt, dict) and isinstance(scaling, list)
    py_time = float(opt["python"]["median_s"])
    np_time = float(opt["numpy"]["median_s"])
    speedup = float(opt["speedup"])
    lines = [
        "# Rezultati mjerenja — Mini projekat 4", "",
        f"Datum (UTC): {report['recorded_at_utc']}", "",
        f"Okruženje: `{report['machine']}`", "",
        "## Metodologija", "",
        f"- Mjerenje: `time.perf_counter`, {report['methodology']['repeat']} ponavljanja, jedno zagrijavanje, medijana.",
        "- Generisanje podataka nije uključeno u trajanje obračuna.",
        "- Python i NumPy računaju nad identičnim generisanim nizovima; provjera je tačna jednakost cijelog broja centi.",
        "- Dask rezultati se provjeravaju naspram NumPy-ja na svakoj veličini.", "",
        "## Profilisanje i ubrzanje", "",
        "Profilisanje (`cProfile`) referentne verzije: [profiling.txt](profiling.txt).", "",
        "| Implementacija | Broj redova | Medijana (s) |", "|---|---:|---:|",
        f"| Python petlja | {opt['rows']:,} | {py_time:.6f} |",
        f"| NumPy vektorizacija | {opt['rows']:,} | {np_time:.6f} |", "",
        f"**Izmjereno ubrzanje: {speedup:.2f}×**. " + ("Uslov >= 5× je ostvaren." if speedup >= 5 else "Uslov >= 5× nije ostvaren na ovom računaru."),
        "", "## Skaliranje uz Dask", "",
        f"Veličina particije: {report['chunk_size']:,} redova.", "",
        "| Redova | NumPy medijana (s) | Dask medijana (s) | NumPy/Dask | Isti rezultat |",
        "|---:|---:|---:|---:|---|",
    ]
    for item in scaling:
        lines.append(f"| {item['rows']:,} | {float(item['numpy_median_s']):.6f} | {float(item['dask_median_s']):.6f} | {float(item['dask_vs_numpy_ratio']):.2f}× | Da |")
    lines += [
        "", "![Stvarna mjerenja](benchmark.png)", "",
        "## Zaključak", "",
        "Vektorizacija uklanja Python petlju po pojedinačnoj rezervaciji i ovdje je ubrzanje izmjereno na istoj ulaznoj kolekciji.",
        "Dask radi nad particijama i omogućava paralelizovanu, odloženu obradu, ali ima troškove raspoređivanja zadataka. "
        "Zato Dask ne mora biti brži od NumPy-ja na jednoj mašini; rezultati su prikazani bez uljepšavanja.",
        "U realnom sistemu izbor pristupa zavisio bi od dostupne memorije, veličine podataka i organizacije skladištenja.",
        "", "## Ograničenja", "",
        "Podaci su deterministički sintetisani, nisu stvarne rezervacije. Nije mjereno učitavanje sa diska. "
        "Potrošnja memorije i performanse na drugoj opremi mogu se razlikovati.",
    ]
    (out / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def create_graph(report: dict[str, object], out: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    scaling = report["scaling"]
    sizes = [str(x["rows"]) for x in scaling]
    np_values = [float(x["numpy_median_s"]) for x in scaling]
    dask_values = [float(x["dask_median_s"]) for x in scaling]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x = list(range(len(sizes)))
    width = 0.35
    ax.bar([i - width / 2 for i in x], np_values, width, label="NumPy")
    ax.bar([i + width / 2 for i in x], dask_values, width, label="Dask")
    ax.set_xticks(x, sizes)
    ax.set_xlabel("Broj rezervacija")
    ax.set_ylabel("Medijana vremena (s)")
    ax.set_title("Skaliranje analize rezervacija")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out / "benchmark.png", dpi=160)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Profilisanje i benchmark analize rezervacija")
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--sizes", type=int, nargs="+", default=[100_000, 500_000, 1_000_000])
    parser.add_argument("--repeat", type=int, default=5)
    parser.add_argument("--chunk-size", type=int, default=100_000)
    parser.add_argument("--out", type=Path, default=Path("reports"))
    args = parser.parse_args()
    result = run_benchmark(args.rows, args.sizes, args.repeat, args.chunk_size, args.out)
    speedup = result["optimization"]["speedup"]
    print(f"Gotovo. NumPy ubrzanje: {speedup:.2f}x; izvještaj: {args.out / 'RESULTS.md'}")
    print("Provjerite tabelu, grafik i stvarne rezultate prije predaje.")


if __name__ == "__main__":
    main()
