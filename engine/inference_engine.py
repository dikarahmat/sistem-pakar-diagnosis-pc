"""Mesin inferensi: Forward Chaining + Certainty Factor (CF).

Alur singkat:
1. Fakta awal (gejala dari pengguna beserta CF-nya) dimasukkan ke working memory.
2. Setiap putaran, semua aturan yang premisnya terpenuhi "ditembakkan" (fired).
3. CF aturan  = min(CF semua premis) x CF pakar          (premis AND -> min)
4. CF gabungan untuk kesimpulan yang sama:
       CF_baru = CF_lama + CF_aturan x (1 - CF_lama)     (kombinasi paralel MYCIN)
5. Ulangi sampai tidak ada aturan baru yang dapat ditembakkan.
"""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from engine.knowledge_loader import KnowledgeBase, Rule

# Fakta dianggap "terpenuhi" jika CF-nya minimal sebesar ambang ini.
FACT_THRESHOLD = 0.2


@dataclass
class FiredRule:
    """Catatan satu aturan yang ditembakkan (untuk fitur penjelasan)."""
    round_no: int
    rule: Rule
    premise_cfs: Dict[str, float]
    min_premise_cf: float
    rule_cf: float


@dataclass
class InferenceResult:
    facts: Dict[str, float] = field(default_factory=dict)         # working memory akhir
    fired_rules: List[FiredRule] = field(default_factory=list)    # jejak penalaran
    ranking: List[Tuple[str, float]] = field(default_factory=list)  # (id diagnosis, CF) menurun


def combine_cf(cf_old: float, cf_new: float) -> float:
    """Kombinasi dua CF positif untuk kesimpulan yang sama."""
    return cf_old + cf_new * (1 - cf_old)


class InferenceEngine:
    def __init__(self, kb: KnowledgeBase, threshold: float = FACT_THRESHOLD):
        self.kb = kb
        self.threshold = threshold

    def _validate_input(self, user_facts: Dict[str, float]) -> None:
        for fact_id, cf in user_facts.items():
            if fact_id not in self.kb.symptoms:
                raise ValueError(f"Gejala tidak dikenal: '{fact_id}'")
            if not isinstance(cf, (int, float)) or not 0 <= cf <= 1:
                raise ValueError(f"Nilai CF untuk {fact_id} harus 0..1, bukan {cf!r}")

    def _is_satisfied(self, rule: Rule, memory: Dict[str, float]) -> bool:
        return all(memory.get(p, 0.0) >= self.threshold for p in rule.premises)

    def infer(self, user_facts: Dict[str, float]) -> InferenceResult:
        """Menjalankan forward chaining dan mengembalikan hasil lengkap + jejaknya."""
        self._validate_input(user_facts)

        # Working memory awal: hanya gejala yang cukup diyakini pengguna.
        memory = {f: cf for f, cf in user_facts.items() if cf >= self.threshold}
        result = InferenceResult()
        already_fired = set()
        round_no = 0

        while True:
            round_no += 1
            # Evaluasi semua aturan terhadap kondisi memory di awal putaran.
            ready = [r for r in self.kb.rules
                     if r.id not in already_fired and self._is_satisfied(r, memory)]
            if not ready:
                break  # tidak ada aturan baru -> inferensi selesai

            new_conclusions: List[Tuple[str, float]] = []
            for rule in ready:
                premise_cfs = {p: memory[p] for p in rule.premises}
                min_cf = min(premise_cfs.values())          # AND -> ambil CF terkecil
                rule_cf = min_cf * rule.cf                  # kalikan dengan CF pakar
                new_conclusions.append((rule.conclusion, rule_cf))
                already_fired.add(rule.id)
                result.fired_rules.append(
                    FiredRule(round_no, rule, premise_cfs, min_cf, rule_cf))

            # Terapkan kesimpulan setelah semua aturan putaran ini dievaluasi.
            for conclusion, rule_cf in new_conclusions:
                memory[conclusion] = combine_cf(memory.get(conclusion, 0.0), rule_cf)

        result.facts = memory
        result.ranking = sorted(
            ((fid, cf) for fid, cf in memory.items() if fid in self.kb.diagnoses),
            key=lambda item: (-item[1], item[0]))
        return result
