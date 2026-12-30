# LedgerLens ID — Nebius AI Builder Hackathon

**A cited-evidence finance agent for Indonesian SMEs.** Upload financial
documents (invoices, vouchers, bank history) → it extracts, reconciles, and
answers with line-level citations. A figure with no source is withheld
(abstain), never invented.

**Try it:** https://irohalmuk-jpg.github.io/ledgerlens-id/ — static demo
(labeled in-page): the same cited-evidence logic runs in your browser.
The live Token Factory path runs via `server.py` with an API key (below).

## Problem
Indonesian SMEs reconcile invoices against bank statements by hand in
spreadsheets. A generic LLM is dangerous here: one invented amount = a wrong
report. Prompting "please be accurate" is not a control.

## Solution — a deterministic evidence gate in front of the model
1. **Cited extraction** — every IDR figure is captured with its line number
   and verbatim source text (`extract`). Full Indonesian formats:
   `Rp1.500.000`, `Rp2.000.000,00`, `Rp1,5 juta`, `Rp750 ribu`,
   negatives `(Rp250.000)`.
2. **Answer from evidence only** — totals / largest / smallest / counts are
   computed from cited rows; a document with no figures → abstain
   ("Saya tidak punya nilai bersumber untuk itu.").
3. **Reconciliation** — `reconcile()` matches document figures against
   bank-history figures (multiset), flags one-sided figures and the net
   difference for human review. It never auto-fixes.
4. **Model behind the gate** — Nebius **Token Factory** inference (direct
   API call, no third-party router; open model, Nemotron target) writes the
   narrative, but the prompt contains *only cited rows*, and every figure in
   the model's answer must pass the evidence gate (`gate()`) before reaching
   the user. One uncited figure → the whole answer is withheld. A
   hallucinated number is structurally unreachable.

## How Nebius is used
- `tokenfactory.py` calls `https://api.tokenfactory.nebius.com/v1/chat/completions`
  directly (OpenAI-compatible, stdlib `urllib`, temperature 0).
- Config via environment only: `NEBIUS_API_KEY`, `NEBIUS_MODEL`,
  `NEBIUS_BASE_URL` (see `.env.example`). The key is never hardcoded,
  logged, or sent to the browser.
- **No key yet? Honest mock mode:** the pipeline runs end-to-end with a
  deterministic, clearly-labeled mock narrative composed from cited rows
  only — it never pretends to be a live model call. Add the key + model id
  and the same code path goes live.

## Run it (Python 3 stdlib only, zero dependencies)
```
python3 demo.py                       # cited total, abstain, reconciliation
python3 server.py                     # web demo at http://127.0.0.1:8765
python3 tests/test_ledgerlens.py      # core tests
python3 tests/test_tokenfactory.py    # gate + mock pipeline tests
```
Live mode:
```
NEBIUS_API_KEY=... NEBIUS_MODEL=<catalog model id> python3 server.py
```

## Evidence so far
- Evolution of LedgerAgent: Future AGI groundedness eval **3/3 Passed**
  (https://github.com/irohalmuk-jpg/ledgeragent-future-agi).
- Local core + gate tested offline (see tests above); synthetic demo data
  only, no real financial data in this repo.

## Honest limits
- The gate checks numeric claims; non-numeric hallucination needs a separate
  eval/guardrail layer.
- Reconciliation matches exact amounts; equal amounts from different
  transactions can cross-match — flagged for review, not decided.
- Live Token Factory call is pending the Builder Program API key
  (secure entry, never via chat). Deadline 11 Mar 2027 12:00 Pacific,
  $50,000 cash prize pool.

## Bahasa Indonesia (ringkas)
Agen bukti keuangan UMKM: ekstrak nominal bersitasi baris, rekonsiliasi
invoice vs mutasi, jawab hanya dari bukti, abstain bila tanpa sumber.
Model Nebius Token Factory menulis narasi di belakang gerbang bukti —
nominal karangan ditahan sebelum sampai ke pengguna. Tanpa API key,
mode mock berlabel jelas; dengan key, jalur kode yang sama jadi live.

MIT licensed. Built solo for the Nebius AI Builder Hackathon.
