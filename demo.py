"""Demo LedgerLens ID — dokumen sintetis, tanpa data asli. python3 demo.py"""
from ledgerlens import answer, reconcile, fmt_idr

INVOICE = """Invoice INV-001 PT Contoh Medika Rp1.500.000
Invoice INV-002 PT Contoh Medika Rp2.000.000,00
Biaya kirim Rp750 ribu
Retur barang (Rp250.000)"""

BANK = """12/12 TRF PT CONTOH MEDIKA Rp1.500.000
13/12 TRF PT CONTOH MEDIKA Rp2.000.000
13/12 BIAYA ADMIN Rp6.500"""

if __name__ == "__main__":
    for q in ["Berapa totalnya?", "Nominal terbesar?", "Berapa transaksi?"]:
        a = answer(q, INVOICE)
        print(f"Q: {q}\n   {a['answer']}")
        for c in a["citations"]:
            print(f"   sitasi: {c}")
    a = answer("Berapa totalnya?", "dokumen tanpa nominal")
    print(f"Q: total dokumen kosong?\n   ABSTAIN: {a['answer']}")

    r = reconcile(INVOICE, BANK)
    print(f"\nRekonsiliasi invoice vs bank: cocok {len(r['matched'])} baris, "
          f"seimbang={r['balanced']}, selisih {fmt_idr(r['difference_idr'])}")
    for x in r["doc_only"]:
        print(f"   hanya di dokumen {fmt_idr(x['amount_idr'])} <- {x['citation']}")
    for x in r["bank_only"]:
        print(f"   hanya di bank    {fmt_idr(x['amount_idr'])} <- {x['citation']}")
