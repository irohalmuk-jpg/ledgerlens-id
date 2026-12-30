"""LedgerLens ID core: extract cited IDR figures, reconcile, abstain without source.

Deterministic evidence gate for Indonesian financial documents. Every figure
the agent states must trace to a source line; anything else is withheld
(abstain), never invented. Stdlib only, runs fully offline; the Nebius Token
Factory model layer sits *behind* this gate, so a hallucinated number from
the model still cannot reach the user.
"""
import re

# Rp1.500.000 | Rp 1.500.000,00 | (Rp250.000) negative | Rp1,5 juta | Rp750 ribu
AMOUNT = re.compile(
    r"(?P<neg>\()?\s*Rp\s?(?P<num>[\d.]+(?:,\d+)?)\s*(?P<unit>juta|ribu|rb|jt)?\s*(?(neg)\))",
    re.IGNORECASE,
)
UNIT_MULT = {"juta": 1_000_000, "jt": 1_000_000, "ribu": 1_000, "rb": 1_000}


def _parse_idr(num: str, unit: str | None) -> int:
    """Indonesian format: '.' thousands separator, ',' decimal separator."""
    if unit:  # Rp1,5 juta -> 1.5 * 1_000_000 ; Rp750 ribu -> 750_000
        value = float(num.replace(".", "").replace(",", "."))
        return int(round(value * UNIT_MULT[unit.lower()]))
    whole = num.split(",")[0].replace(".", "")  # drop sen: ,00
    return int(whole)


def extract(text: str) -> list[dict]:
    """All cited IDR figures: value + 1-based source line + verbatim source."""
    rows = []
    for i, line in enumerate(text.splitlines(), 1):
        for m in AMOUNT.finditer(line):
            amount = _parse_idr(m.group("num"), m.group("unit"))
            if m.group("neg"):
                amount = -amount
            rows.append({"line": i, "amount_idr": amount, "source": line.strip()})
    return rows


def fmt_idr(amount: int) -> str:
    sign = "-" if amount < 0 else ""
    return f"{sign}Rp{abs(amount):,}".replace(",", ".")


def _cite(row: dict) -> str:
    return f"baris {row['line']}: {row['source']}"


def answer(question: str, text: str) -> dict:
    """Answer total / terbesar / terkecil / jumlah baris from cited rows only."""
    rows = extract(text)
    if not rows:
        return {"answer": "Saya tidak punya nilai bersumber untuk itu.",
                "citations": [], "abstained": True}
    q = question.lower()
    if "terbesar" in q or "maksimum" in q:
        r = max(rows, key=lambda x: x["amount_idr"])
        return {"answer": f"Nominal terbesar {fmt_idr(r['amount_idr'])}",
                "citations": [_cite(r)], "abstained": False}
    if "terkecil" in q or "minimum" in q:
        r = min(rows, key=lambda x: x["amount_idr"])
        return {"answer": f"Nominal terkecil {fmt_idr(r['amount_idr'])}",
                "citations": [_cite(r)], "abstained": False}
    if "berapa baris" in q or "jumlah baris" in q or "berapa transaksi" in q:
        return {"answer": f"{len(rows)} baris nominal bersumber",
                "citations": [_cite(r) for r in rows], "abstained": False}
    total = sum(r["amount_idr"] for r in rows)
    return {"answer": f"Total bersumber {fmt_idr(total)}",
            "citations": [_cite(r) for r in rows], "abstained": False}


def reconcile(doc_text: str, bank_text: str) -> dict:
    """Match document figures against bank-history figures (multiset match).

    Returns matched pairs plus unmatched figures on each side with citations,
    and the net difference. Unmatched = needs human review, never auto-fixed.
    """
    doc, bank = extract(doc_text), extract(bank_text)
    pool = list(bank)
    matched, doc_only = [], []
    for r in doc:
        hit = next((b for b in pool if b["amount_idr"] == r["amount_idr"]), None)
        if hit is None:
            doc_only.append(r)
        else:
            pool.remove(hit)
            matched.append({"amount_idr": r["amount_idr"],
                            "doc": _cite(r), "bank": _cite(hit)})
    diff = sum(r["amount_idr"] for r in doc_only) - sum(r["amount_idr"] for r in pool)
    return {
        "matched": matched,
        "doc_only": [{"amount_idr": r["amount_idr"], "citation": _cite(r)} for r in doc_only],
        "bank_only": [{"amount_idr": r["amount_idr"], "citation": _cite(r)} for r in pool],
        "difference_idr": diff,
        "balanced": not doc_only and not pool,
    }
