# Submission packet — LedgerLens ID, Nebius AI Builder Hackathon

Status 30 Des 2026: PUBLISHED — repo https://github.com/irohalmuk-jpg/ledgerlens-id (PUBLIC, master), demo statis berlabel https://irohalmuk-jpg.github.io/ledgerlens-id/ (HTTP 200 terverifikasi). BELUM submit Devpost.
Deadline 11 Mar 2027 12:00 Pacific (~12 Mar 2027 03:00 WIB) — target
submit selesai 11 Mar 2027 WIB. Hadiah Grand $20.000 / 2nd $15.000 /
3rd $10.000 / Best NVIDIA $5.000 (tunai), Tavily $5.000 kredit,
Composio 1 thn Pro + $4.000 kredit. Satu proyek maks 1 Overall + 1 Bonus.

## Sudah jadi lokal
- `ledgerlens.py` inti ekstraksi bersitasi/abstain/rekonsiliasi.
- `tokenfactory.py` integrasi Token Factory langsung (env-only key,
  mock berlabel bila tanpa key) + gerbang bukti `gate()`.
- `server.py` + `app/index.html` demo web lokal (ask + reconcile).
- Tests core + tokenfactory, `demo.py`, contoh sintetis `examples/`.
- README Inggris + ringkas ID, LICENSE MIT, `.env.example`, `.gitignore`.

## Langkah tersisa (urutan)
1. Almuk cek email approval Builder Program di irohalmuk@gmail.com
   (kredit $75 belum terbukti cair). Jangan buat API key sebelum approval.
2. Buat API key Token Factory via secure entry, simpan env lokal mode 600,
   jangan lewat chat. Verifikasi model id Nemotron dari katalog resmi.
3. Bukti live: satu call `/models` + satu chat completion, catat hasil
   gate pada jawaban model asli. Perbaiki prompt bila gate sering menolak.
4. ~~Publish repo~~ SELESAI 30 Des 2026 (lihat status di atas).
5. Video YouTube publik ≤3 menit, audio Inggris menjelaskan pemakaian
   Nebius: masalah UMKM → ekstraksi bersitasi → model di belakang gate →
   nominal karangan ditahan → rekonsiliasi selisih.
6. Submit Devpost: deskripsi Inggris, repo, demo, video, feedback
   questions, pilih partner tools (NVIDIA bila Nemotron terpakai nyata;
   Tavily hanya bila runtime call benar-benar ditambah).

## Draft deskripsi Devpost (Inggris, copy-ready)
LedgerLens ID is a cited-evidence finance agent for Indonesian SMEs.
It extracts every IDR figure from invoices/vouchers/bank history with
line-level citations, reconciles documents against bank statements, and
answers only from cited evidence — abstaining when there is no source.
Nebius Token Factory inference (direct API, open model) writes the
narrative behind a deterministic evidence gate: the prompt contains only
cited rows, and any figure in the model's answer that is not a cited
figure or their total causes the whole answer to be withheld. A
hallucinated amount is structurally unreachable, not just discouraged.

## Batas jujur
- Belum ada panggilan Token Factory live terbukti (menunggu key).
- Gate memeriksa klaim nominal; halusinasi non-nominal di luar cakupan.
- Menang tidak bisa dijanjikan: 3 overall + 3 bonus, peserta global.
