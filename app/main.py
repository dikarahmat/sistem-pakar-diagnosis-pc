"""Antarmuka CLI Sistem Pakar Diagnosis Kerusakan PC.

Contoh:
    python -m app.main                                  # mode interaktif
    python -m app.main --facts "G01=0.8,G13=1.0"        # mode langsung (tanpa tanya)
    python -m app.main --list-symptoms                  # daftar kode gejala
"""
import argparse
import sys
from typing import Dict

from engine.explanation import explain
from engine.inference_engine import InferenceEngine
from engine.knowledge_loader import KnowledgeBase, KnowledgeBaseError, load_knowledge_base

# Pilihan tingkat keyakinan pengguna -> nilai CF.
CF_CHOICES = {
    "0": ("Tidak", 0.0),
    "1": ("Sedikit yakin", 0.4),
    "2": ("Cukup yakin", 0.6),
    "3": ("Yakin", 0.8),
    "4": ("Sangat yakin", 1.0),
}


def parse_facts_argument(raw: str) -> Dict[str, float]:
    """Mengubah teks 'G01=0.8,G13=1.0' menjadi dictionary {gejala: CF}."""
    facts = {}
    for pair in filter(None, (p.strip() for p in raw.split(","))):
        if "=" not in pair:
            raise ValueError(f"Format salah '{pair}'. Gunakan KODE=NILAI, mis. G01=0.8")
        key, value = pair.split("=", 1)
        try:
            facts[key.strip().upper()] = float(value)
        except ValueError:
            raise ValueError(f"Nilai CF bukan angka pada '{pair}'")
    return facts


def ask_symptom(symptom_id: str, text: str) -> float:
    """Menanyakan satu gejala; input kosong dianggap 0 dan input salah diulang."""
    while True:
        answer = input(f"[{symptom_id}] {text}\n    Pilihan (0-4, Enter = 0): ").strip()
        if answer == "":
            return 0.0
        if answer in CF_CHOICES:
            return CF_CHOICES[answer][1]
        print("    ! Pilihan tidak valid, masukkan angka 0 sampai 4.")


def run_interactive(kb: KnowledgeBase) -> Dict[str, float]:
    print("\nJawab tiap gejala sesuai tingkat keyakinan Anda:")
    print("  " + " | ".join(f"{k} = {label}" for k, (label, _) in CF_CHOICES.items()) + "\n")
    facts = {}
    for symptom_id, text in kb.symptoms.items():
        cf = ask_symptom(symptom_id, text)
        if cf > 0:
            facts[symptom_id] = cf
    return facts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Sistem Pakar Diagnosis Kerusakan PC")
    parser.add_argument("--facts", help='Gejala langsung, mis. "G01=0.8,G13=1.0"')
    parser.add_argument("--list-symptoms", action="store_true", help="Tampilkan daftar gejala")
    parser.add_argument("--no-trace", action="store_true", help="Sembunyikan jejak aturan aktif")
    args = parser.parse_args(argv)

    try:
        kb = load_knowledge_base()
    except KnowledgeBaseError as err:
        print(f"Gagal memuat basis pengetahuan: {err}")
        return 1

    if args.list_symptoms:
        for symptom_id, text in kb.symptoms.items():
            print(f"{symptom_id}: {text}")
        return 0

    print("SISTEM PAKAR DIAGNOSIS KERUSAKAN PC (Forward Chaining + Certainty Factor)")
    try:
        facts = parse_facts_argument(args.facts) if args.facts is not None else run_interactive(kb)
        result = InferenceEngine(kb).infer(facts)
    except ValueError as err:
        print(f"Input tidak valid: {err}")
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan oleh pengguna.")
        return 130

    print()
    print(explain(result, kb, show_trace=not args.no_trace))
    return 0


if __name__ == "__main__":
    sys.exit(main())
