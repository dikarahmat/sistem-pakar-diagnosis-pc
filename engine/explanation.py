"""Fitur penjelasan (explanation facility): mengubah hasil inferensi menjadi teks."""
from engine.inference_engine import InferenceResult, FACT_THRESHOLD
from engine.knowledge_loader import KnowledgeBase

LINE = "=" * 70


def _pct(cf: float) -> str:
    return f"{cf * 100:.1f}%"


def explain(result: InferenceResult, kb: KnowledgeBase, show_trace: bool = True) -> str:
    """Menyusun laporan: kesimpulan, peringkat, fakta terpenuhi, aturan aktif, dan saran."""
    out = []

    # 1. Kesimpulan
    out += [LINE, "HASIL DIAGNOSIS", LINE]
    if not result.ranking or result.ranking[0][1] < FACT_THRESHOLD:
        out.append("Tidak ada aturan yang cocok dengan gejala yang dimasukkan.")
        out.append("Coba tambahkan gejala lain atau periksa PC secara langsung.")
        return "\n".join(out)

    top_id, top_cf = result.ranking[0]
    out.append(f"Dugaan utama : {kb.label(top_id)} (keyakinan {_pct(top_cf)})")
    out.append("\nPeringkat dugaan:")
    for position, (diag_id, cf) in enumerate(result.ranking, start=1):
        out.append(f"  {position}. [{diag_id}] {kb.label(diag_id)} - {_pct(cf)}")

    # 2. Fakta yang terpenuhi
    out += ["", LINE, "FAKTA TERPENUHI", LINE]
    for fact_id, cf in sorted(result.facts.items()):
        if fact_id in kb.symptoms:
            out.append(f"  [{fact_id}] {kb.label(fact_id)} (CF {cf:.2f})")
    for fact_id, cf in sorted(result.facts.items()):
        if fact_id in kb.intermediates:
            out.append(f"  [{fact_id}] (turunan) {kb.label(fact_id)} (CF {cf:.3f})")

    # 3. Jejak aturan aktif
    if show_trace:
        out += ["", LINE, "ATURAN AKTIF (JEJAK FORWARD CHAINING)", LINE]
        current_round = 0
        for fired in result.fired_rules:
            if fired.round_no != current_round:
                current_round = fired.round_no
                out.append(f"Putaran {current_round}:")
            rule = fired.rule
            premises = " AND ".join(rule.premises)
            premise_values = ", ".join(f"{p}={cf:.3f}" for p, cf in fired.premise_cfs.items())
            out.append(f"  {rule.id}: IF {premises} THEN {rule.conclusion} (CF pakar {rule.cf:.2f})")
            out.append(f"       min({premise_values}) = {fired.min_premise_cf:.3f}"
                       f"  ->  {fired.min_premise_cf:.3f} x {rule.cf:.2f} = {fired.rule_cf:.3f}")

    # 4. Alasan + saran untuk dugaan utama
    out += ["", LINE, f"ALASAN & SARAN UNTUK: {kb.label(top_id)}", LINE]
    reasons = [f for f in result.fired_rules if f.rule.conclusion == top_id]
    out.append(f"Aturan yang mendukung ({len(reasons)}): "
               + ", ".join(f.rule.id for f in reasons))
    out.append(kb.diagnoses[top_id]["description"])
    out.append("\nLangkah penanganan:")
    for step_no, step in enumerate(kb.diagnoses[top_id]["solutions"], start=1):
        out.append(f"  {step_no}. {step}")
    out.append("\nCatatan: hasil ini bersifat dugaan awal. Matikan dan cabut listrik "
               "PC sebelum membuka casing.")
    return "\n".join(out)
