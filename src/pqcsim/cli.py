import json
from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.table import Table

from pqcsim.bench.pqc_kem import bench_kem, list_kems, pick_default_kems

app = typer.Typer(help="Post-Quantum Cryptography Benchmark Simulator")
console = Console()


@app.command()
def list():
    """List available PQC KEM algorithms."""
    kems = list_kems()
    console.print(f"[bold]Enabled KEMs:[/bold] {len(kems)}")
    for k in kems[:50]:
        console.print(f"  - {k}")
    if len(kems) > 50:
        console.print(f"  ... ({len(kems) - 50} more)")


@app.command()
def run_kem(
    alg: Optional[List[str]] = typer.Option(
        None, "--alg", "-a", help="KEM algorithm(s) to benchmark"
    ),
    iterations: int = typer.Option(200, "--iterations", "-n"),
    warmup: int = typer.Option(20, "--warmup", "-w"),
    out: Path = typer.Option(Path("results_kem.json"), "--out", "-o"),
):
    """Benchmark PQC KEMs (keygen / encap / decap) and write JSON results."""
    algs = alg if alg else pick_default_kems()
    results = []

    for a in algs:
        console.print(f"\n[bold]Benchmarking:[/bold] {a}")
        r = bench_kem(a, iterations=iterations, warmup=warmup)
        results.append(r)

        table = Table(title=a)
        table.add_column("Metric")
        table.add_column("Mean (ms)", justify="right")
        table.add_column("Median (ms)", justify="right")
        table.add_column("P95 (ms)", justify="right")
        table.add_column("StdDev (ms)", justify="right")

        for metric in ("keygen", "encap", "decap"):
            s = r[metric]
            table.add_row(
                metric,
                f"{s['mean_ms']:.3f}",
                f"{s['median_ms']:.3f}",
                f"{s['p95_ms']:.3f}",
                f"{s['stdev_ms']:.3f}",
            )

        console.print(table)
        console.print(
            f"Sizes: pk={r['sizes']['public_key_bytes']}B, "
            f"ct={r['sizes']['ciphertext_bytes']}B, "
            f"ss={r['sizes']['shared_secret_bytes']}B"
        )

    out.write_text(json.dumps({"kems": results}, indent=2))
    console.print(f"\n[green]Wrote[/green] {out}")


if __name__ == "__main__":
    app()
