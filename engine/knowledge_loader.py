"""Memuat dan memvalidasi basis pengetahuan (knowledge base) dari file JSON.

Validasi dilakukan di sini agar mesin inferensi cukup fokus pada penalaran
dan basis pengetahuan dijamin konsisten/bebas konflik sebelum dipakai.
"""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

KB_DIR = Path(__file__).resolve().parent.parent / "knowledge_base"


class KnowledgeBaseError(Exception):
    """Dilempar jika isi basis pengetahuan tidak valid."""


@dataclass(frozen=True)
class Rule:
    """Satu aturan: IF semua premis terpenuhi THEN konklusi dengan CF pakar."""
    id: str
    premises: Tuple[str, ...]
    conclusion: str
    cf: float


@dataclass
class KnowledgeBase:
    symptoms: Dict[str, str]        # id gejala  -> teks gejala
    intermediates: Dict[str, str]   # id fakta antara -> teks
    diagnoses: Dict[str, dict]      # id kerusakan -> data (name, description, solutions)
    rules: List[Rule]

    def label(self, fact_id: str) -> str:
        """Teks yang mudah dibaca untuk id gejala/fakta antara/diagnosis."""
        if fact_id in self.symptoms:
            return self.symptoms[fact_id]
        if fact_id in self.intermediates:
            return self.intermediates[fact_id]
        if fact_id in self.diagnoses:
            return self.diagnoses[fact_id]["name"]
        return fact_id


def _read_json(path: Path):
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        raise KnowledgeBaseError(f"File basis pengetahuan tidak ditemukan: {path}")
    except json.JSONDecodeError as err:
        raise KnowledgeBaseError(f"Format JSON salah pada {path.name}: {err}")


def load_knowledge_base(kb_dir: Path = KB_DIR) -> KnowledgeBase:
    """Membaca semua file basis pengetahuan lalu memvalidasinya."""
    symptoms = {item["id"]: item["text"] for item in _read_json(kb_dir / "symptoms.json")}
    diagnoses = {item["id"]: item for item in _read_json(kb_dir / "diagnoses.json")}
    rules_data = _read_json(kb_dir / "rules.json")
    intermediates = {item["id"]: item["text"] for item in rules_data["intermediate_facts"]}

    rules = [
        Rule(r["id"], tuple(r["if"]), r["then"], float(r["cf"]))
        for r in rules_data["rules"]
    ]
    kb = KnowledgeBase(symptoms, intermediates, diagnoses, rules)
    validate_knowledge_base(kb)
    return kb


def validate_knowledge_base(kb: KnowledgeBase) -> None:
    """Memeriksa konsistensi aturan: id unik, referensi valid, CF sah, tanpa duplikat."""
    seen_ids = set()
    seen_signatures = set()
    known_premises = set(kb.symptoms) | set(kb.intermediates)
    known_conclusions = set(kb.intermediates) | set(kb.diagnoses)

    for rule in kb.rules:
        if rule.id in seen_ids:
            raise KnowledgeBaseError(f"ID aturan ganda: {rule.id}")
        seen_ids.add(rule.id)

        if not rule.premises:
            raise KnowledgeBaseError(f"{rule.id}: premis tidak boleh kosong")
        for premise in rule.premises:
            if premise not in known_premises:
                raise KnowledgeBaseError(f"{rule.id}: premis tidak dikenal '{premise}'")
        if rule.conclusion not in known_conclusions:
            raise KnowledgeBaseError(f"{rule.id}: konklusi tidak dikenal '{rule.conclusion}'")
        if not 0 < rule.cf <= 1:
            raise KnowledgeBaseError(f"{rule.id}: CF harus di antara (0, 1], bukan {rule.cf}")

        # Aturan yang menyimpulkan fakta antara hanya boleh memakai gejala langsung,
        # sehingga urutan penembakan aturan (forward chaining) selalu stabil.
        if rule.conclusion in kb.intermediates and any(p in kb.intermediates for p in rule.premises):
            raise KnowledgeBaseError(
                f"{rule.id}: fakta antara tidak boleh bergantung pada fakta antara lain"
            )

        signature = (frozenset(rule.premises), rule.conclusion)
        if signature in seen_signatures:
            raise KnowledgeBaseError(f"{rule.id}: duplikat aturan (premis & konklusi sama)")
        seen_signatures.add(signature)
