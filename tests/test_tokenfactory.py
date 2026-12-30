import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.pop("NEBIUS_API_KEY", None)
os.environ.pop("NEBIUS_MODEL", None)

from ledgerlens import extract
from tokenfactory import ask, build_prompt, config, gate, live

DOC = "Invoice A Rp1.500.000\nInvoice B Rp2.000.000\nKirim Rp750 ribu"


def test_mock_pipeline_cited():
    a = ask("Berapa totalnya?", DOC)
    assert a["mode"] == "mock-no-api-key" and not a["abstained"]
    assert "Rp4.250.000" in a["answer"] and len(a["citations"]) == 3
    assert a["gate"]["passed"]


def test_ask_abstains_without_evidence():
    a = ask("total?", "dokumen tanpa nominal")
    assert a["abstained"] and a["citations"] == []


def test_gate_rejects_hallucinated_figure():
    rows = extract(DOC)
    v = gate("Totalnya Rp9.999.999 menurut saya.", rows)
    assert not v["passed"] and v["uncited_idr"] == [9999999]


def test_gate_accepts_cited_and_total():
    rows = extract(DOC)
    v = gate("Rp1.500.000 + Rp2.000.000 + Rp750.000 = Rp4.250.000", rows)
    assert v["passed"] and v["uncited_idr"] == []


def test_prompt_contains_only_cited_rows():
    msgs = build_prompt("total?", extract(DOC))
    joined = msgs[0]["content"] + msgs[1]["content"]
    assert "baris 1" in joined and "Rp1.500.000" in joined
    assert "jangan mengarang" in joined.lower()


def test_no_key_means_not_live():
    assert live() is False
    assert config()["base_url"] == "https://api.tokenfactory.nebius.com/v1"


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns:
        f()
    print(f"{len(fns)}/{len(fns)} tests PASS")
