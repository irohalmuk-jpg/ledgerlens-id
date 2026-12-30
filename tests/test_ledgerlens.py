import sys; import os; sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
from ledgerlens import extract, answer
def test_extract_cited():
    r=extract("Invoice A Rp1.500.000\nInvoice B Rp2.000.000")
    assert [x["amount_idr"] for x in r]==[1500000,2000000] and r[0]["line"]==1
def test_answer_total():
    a=answer("total?","Invoice A Rp1.500.000\nInvoice B Rp2.000.000")
    assert not a["abstained"] and "3.500.000" in a["answer"] and len(a["citations"])==2
def test_abstain_no_source():
    a=answer("total?","tidak ada angka di sini")
    assert a["abstained"] and a["citations"]==[]
from ledgerlens import reconcile, fmt_idr
def test_parse_variants():
    r=extract("A Rp2.000.000,00\nB Rp1,5 juta\nC Rp750 ribu\nD (Rp250.000)")
    assert [x["amount_idr"] for x in r]==[2000000,1500000,750000,-250000]
def test_terbesar_terkecil():
    t="A Rp1.500.000\nB Rp2.000.000"
    assert "2.000.000" in answer("terbesar?",t)["answer"]
    assert "1.500.000" in answer("terkecil?",t)["answer"]
def test_reconcile_flags_unmatched():
    r=reconcile("Inv Rp1.500.000\nKirim Rp750 ribu","TRF Rp1.500.000\nAdmin Rp6.500")
    assert len(r["matched"])==1 and not r["balanced"]
    assert r["doc_only"][0]["amount_idr"]==750000 and r["bank_only"][0]["amount_idr"]==6500
    assert r["difference_idr"]==743500
def test_reconcile_balanced():
    r=reconcile("A Rp100.000\nB Rp100.000","X Rp100.000\nY Rp100.000")
    assert r["balanced"] and r["difference_idr"]==0
def test_fmt():
    assert fmt_idr(3500000)=="Rp3.500.000" and fmt_idr(-250000)=="-Rp250.000"
if __name__=="__main__":
    import traceback
    fns=[v for k,v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns: f()
    print(f"{len(fns)}/{len(fns)} tests PASS")
