@"
## PQC KEM Benchmarks (Windows)

This project benchmarks post-quantum Key Encapsulation Mechanisms (KEMs) using **Open Quantum Safe (liboqs)** via the
**liboqs-python** bindings on Windows.

### Environment
- OS: Windows (PowerShell)
- liboqs: installed locally (DLL: `C:\liboqs\bin\oqs.dll`)
- Python package: `liboqs-python` (imports as `oqs`)
- Note: You may see a warning if your `liboqs` and `liboqs-python` minor versions differ — benchmarks still run.

### Enabled KEMs (excerpt)
Includes Classic McEliece, Kyber, ML-KEM, NTRU, sntrup761, and FrodoKEM variants.

### Results
Outputs are written as JSON:
- `results_kem.json` (Kyber512/768/1024)
- `results_mlkem.json` (ML-KEM-512/768/1024)

Each result includes:
- **Sizes**: public key (pk), ciphertext (ct), shared secret (ss)
- **Latency (ms)**: mean / median / p95 / stdev for:
  - keypair generation (`keygen`)
  - encapsulation (`encap`)
  - decapsulation (`decap`)

### How to run
List available KEMs:
```bash
python -m pqcsim.cli list
