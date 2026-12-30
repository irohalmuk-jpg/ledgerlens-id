"""Nebius Token Factory integration for LedgerLens ID.

Direct call to the Token Factory API (OpenAI-compatible), no third-party
router — as required by the Nebius AI Builder Hackathon rules for hosted
inference. Stdlib only (urllib), no SDK dependency.

Configuration comes from the environment only; the key is never hardcoded,
logged, or returned:
  NEBIUS_API_KEY   Token Factory API key (absent -> deterministic mock mode)
  NEBIUS_BASE_URL  default https://api.tokenfactory.nebius.com/v1
  NEBIUS_MODEL     model id from the Token Factory catalog, e.g. a Nemotron
                   model for the Best Use of NVIDIA track (verify exact id
                   in the catalog once the key is active)

Mock mode is honest and labeled: with no key it composes the narrative
deterministically from cited rows only, so the full pipeline (extract ->
prompt -> model -> evidence gate) can be demoed and tested offline.
It never pretends to be a live model call.
"""
import json
import os
import urllib.request

from ledgerlens import extract, fmt_idr

DEFAULT_BASE_URL = "https://api.tokenfactory.nebius.com/v1"
ABSTAIN = "Saya tidak punya nilai bersumber untuk itu."


def config() -> dict:
    return {
        "api_key": os.environ.get("NEBIUS_API_KEY", "").strip(),
        "base_url": os.environ.get("NEBIUS_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        "model": os.environ.get("NEBIUS_MODEL", "").strip(),
    }


def live() -> bool:
    c = config()
    return bool(c["api_key"] and c["model"])


def build_prompt(question: str, rows: list[dict]) -> list[dict]:
    """Prompt contains ONLY cited rows — the model never sees raw documents."""
    evidence = "\n".join(
        f"- baris {r['line']}: {fmt_idr(r['amount_idr'])} | {r['source']}"
        for r in rows
    ) or "(tidak ada baris bersumber)"
    system = (
        "Kamu LedgerLens, asisten bukti keuangan UMKM Indonesia. "
        "Jawab HANYA dari baris bukti bersitasi di bawah. "
        "Setiap nominal yang kamu sebut harus persis sama dengan nominal "
        "pada baris bukti atau totalnya. Jika bukti tidak cukup, jawab: "
        f'"{ABSTAIN}" Jangan mengarang angka, tanggal, atau nama.'
    )
    user = f"Bukti bersitasi:\n{evidence}\n\nPertanyaan: {question}"
    return [{"role": "system", "content": system},
            {"role": "user", "content": user}]


def _mock_narrative(question: str, rows: list[dict]) -> str:
    if not rows:
        return ABSTAIN
    total = sum(r["amount_idr"] for r in rows)
    biggest = max(rows, key=lambda r: r["amount_idr"])
    return (
        f"Dari {len(rows)} baris bersumber, totalnya {fmt_idr(total)}. "
        f"Nominal terbesar {fmt_idr(biggest['amount_idr'])} "
        f"(baris {biggest['line']})."
    )


def _live_chat(messages: list[dict], timeout: int = 60) -> str:
    c = config()
    body = json.dumps({
        "model": c["model"],
        "messages": messages,
        "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        c["base_url"] + "/chat/completions",
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + c["api_key"],
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode())
    return data["choices"][0]["message"]["content"].strip()


def gate(model_text: str, rows: list[dict]) -> dict:
    """Evidence gate: every Rp figure in the model text must be a cited
    figure or the cited total. One uncited figure -> whole answer withheld.
    This is the control that makes a hallucinated number unreachable."""
    allowed = {r["amount_idr"] for r in rows}
    if rows:
        allowed.add(sum(r["amount_idr"] for r in rows))
    claimed = [r["amount_idr"] for r in extract(model_text)]
    uncited = [a for a in claimed if a not in allowed]
    return {"passed": not uncited, "claimed_idr": claimed,
            "uncited_idr": uncited}


def ask(question: str, text: str) -> dict:
    """Full pipeline: extract cited rows -> Token Factory (or mock) -> gate."""
    rows = extract(text)
    citations = [f"baris {r['line']}: {r['source']}" for r in rows]
    if not rows:
        return {"answer": ABSTAIN, "citations": [], "abstained": True,
                "mode": "abstain-no-evidence", "gate": None}
    messages = build_prompt(question, rows)
    if live():
        raw, mode = _live_chat(messages), "token-factory-live"
    else:
        raw, mode = _mock_narrative(question, rows), "mock-no-api-key"
    verdict = gate(raw, rows)
    if not verdict["passed"]:
        return {"answer": ABSTAIN, "citations": citations, "abstained": True,
                "mode": mode, "gate": verdict,
                "withheld_reason": "model menyebut nominal tanpa sitasi: "
                + ", ".join(fmt_idr(a) for a in verdict["uncited_idr"])}
    return {"answer": raw, "citations": citations, "abstained": False,
            "mode": mode, "gate": verdict}
