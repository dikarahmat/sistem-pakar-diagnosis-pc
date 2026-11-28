"""Menjalankan skenario uji dari test_cases.json.

Pakai:  python -m tests.run_tests            (ringkasan di terminal)
        python -m tests.run_tests --markdown (tabel Markdown untuk README)
"""
import json
import sys
from pathlib import Path

from engine.inference_engine import FACT_THRESHOLD, InferenceEngine
from engine.knowledge_loader import load_knowledge_base

CASES_FILE = Path(__file__).resolve().parent / "test_cases.json"
CF_TOLERANCE = 0.01


def run_case(engine: InferenceEngine, case: dict):
    """Mengembalikan (teks_keluaran, lulus?) untuk satu kasus uji."""
    try:
        result = engine.infer(case["input"])
    except ValueError:
        return "ValueError (ditangani)", bool(case.get("expect_error"))
    if case.get("expect_error"):
        return "Tidak error", False

    if not result.ranking or result.ranking[0][1] < FACT_THRESHOLD:
        return "Tidak ada kesimpulan", case["expected_top"] is None

    top_id, top_cf = result.ranking[0]
    output = f"{top_id} ({top_cf:.2f})"
    passed = (top_id == case["expected_top"]
              and abs(top_cf - case.get("expected_cf", top_cf)) <= CF_TOLERANCE)
    return output, passed


def describe_expected(case: dict) -> str:
    if case.get("expect_error"):
        return "Error input ditangani"
    if case["expected_top"] is None:
        return "Tidak ada kesimpulan"
    return f"{case['expected_top']} ({case['expected_cf']:.2f})"


def describe_input(case: dict) -> str:
    return ", ".join(f"{k}={v}" for k, v in case["input"].items()) or "(kosong)"


def main() -> int:
    kb = load_knowledge_base()
    engine = InferenceEngine(kb)
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    markdown = "--markdown" in sys.argv

    if markdown:
        print("| ID | Skenario | Input (gejala=CF) | Hasil Diharapkan | Keluaran Aplikasi | Status |")
        print("|----|----------|-------------------|------------------|-------------------|--------|")
    failed = 0
    for case in cases:
        output, passed = run_case(engine, case)
        failed += 0 if passed else 1
        status = "Sesuai" if passed else "Tidak sesuai"
        if markdown:
            print(f"| {case['id']} | {case['description']} | {describe_input(case)} "
                  f"| {describe_expected(case)} | {output} | {status} |")
        else:
            print(f"{case['id']}: {status:12} diharapkan={describe_expected(case)} keluaran={output}")
    if not markdown:
        print(f"\n{len(cases) - failed}/{len(cases)} kasus uji sesuai.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
