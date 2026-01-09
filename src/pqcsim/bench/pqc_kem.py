from __future__ import annotations

import statistics
import time
from dataclasses import dataclass
from typing import Callable, Dict, List, Sequence

import oqs


@dataclass
class BenchStats:
    n: int
    mean_ms: float
    median_ms: float
    p95_ms: float
    stdev_ms: float


def _time_many(fn: Callable[[], None], iterations: int, warmup: int) -> List[float]:
    for _ in range(warmup):
        fn()

    samples_ms: List[float] = []
    for _ in range(iterations):
        t0 = time.perf_counter_ns()
        fn()
        t1 = time.perf_counter_ns()
        samples_ms.append((t1 - t0) / 1_000_000.0)
    return samples_ms


def _stats(samples_ms: Sequence[float]) -> BenchStats:
    s = sorted(samples_ms)
    n = len(s)
    return BenchStats(
        n=n,
        mean_ms=statistics.fmean(s),
        median_ms=statistics.median(s),
        p95_ms=s[int(0.95 * n) - 1] if n else 0.0,
        stdev_ms=statistics.pstdev(s) if n > 1 else 0.0,
    )


def list_kems() -> List[str]:
    return list(oqs.get_enabled_kem_mechanisms())


def pick_default_kems() -> List[str]:
    kems = list_kems()
    preferred = [k for k in kems if k.startswith(("Kyber", "ML-KEM"))]
    return preferred[:3] if preferred else kems[:3]


def bench_kem(alg: str, iterations: int = 200, warmup: int = 20) -> Dict[str, object]:
    client = oqs.KeyEncapsulation(alg)
    server = oqs.KeyEncapsulation(alg)

    pk = client.generate_keypair()
    ct, ss1 = server.encap_secret(pk)
    ss2 = client.decap_secret(ct)

    if ss1 != ss2:
        raise RuntimeError(f"[{alg}] shared secret mismatch")

    sizes = {
        "public_key_bytes": len(pk),
        "ciphertext_bytes": len(ct),
        "shared_secret_bytes": len(ss1),
    }

    def keygen_once():
        client.generate_keypair()

    def encap_once():
        pk2 = client.generate_keypair()
        server.encap_secret(pk2)

    def decap_once():
        pk2 = client.generate_keypair()
        ct2, _ = server.encap_secret(pk2)
        client.decap_secret(ct2)

    return {
        "algorithm": alg,
        "sizes": sizes,
        "keygen": _stats(_time_many(keygen_once, iterations, warmup)).__dict__,
        "encap": _stats(_time_many(encap_once, iterations, warmup)).__dict__,
        "decap": _stats(_time_many(decap_once, iterations, warmup)).__dict__,
    }
