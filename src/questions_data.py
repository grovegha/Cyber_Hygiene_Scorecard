"""
Modul Pembaca Berkas Skenario CSV & Rekomendasi Keamanan
Penanggung Jawab: Firembulan Nurhaniza (Security Research & Assessment) & Galang Rovegha Putera

Aturan sesuai Proposal Mini PBL & Panduan Sprint 1:
- Skenario dummy disimpan di berkas eksternal `skenario.csv` (bukan hardcoded di kode)
  dan dibaca menggunakan `csv.DictReader` dengan penanganan `FileNotFoundError`.
- Total 10 pertanyaan awal terbagi rata dalam 5 kategori (masing-masing 2 pertanyaan):
  1. Password Security
  2. Multi-Factor Authentication (MFA)
  3. Software Update
  4. Data Backup
  5. Message Security
- Setiap pertanyaan memiliki 3 pilihan kebiasaan dengan bobot poin:
  - A (Aman)          = 2 poin
  - B (Kadang-kadang) = 1 poin
  - C (Kurang aman)   = 0 poin
- Tidak pernah meminta password asli, OTP, token, URL berbahaya, atau identitas sensitif.
"""

from __future__ import annotations

import csv
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCENARIO_CSV = _REPO_ROOT / "skenario.csv"

OPTION_QUALITY_LABELS: dict[int, str] = {
    2: "kebiasaan aman - 2 poin",
    1: "kadang-kadang - 1 poin",
    0: "kurang aman - 0 poin",
}


def load_scenarios_from_csv(
    csv_path: str | Path = DEFAULT_SCENARIO_CSV,
    silent: bool = False,
) -> list[dict]:
    """
    Membaca daftar skenario pertanyaan dari berkas CSV eksternal (`skenario.csv`).
    Mengembalikan list kosong tanpa menghentikan program apabila berkas tidak ditemukan.
    """
    target_path = Path(csv_path)
    if not target_path.is_absolute():
        target_path = _REPO_ROOT / target_path

    try:
        with open(target_path, mode="r", encoding="utf-8", newline="") as csv_file:
            rows = list(csv.DictReader(csv_file))
    except FileNotFoundError:
        if not silent:
            print(f"[ERROR] Berkas skenario tidak ditemukan: {target_path}")
        return []

    scenarios: list[dict] = []
    for index, row in enumerate(rows, start=1):
        raw_id = str(row.get("id", index)).strip()
        question_id: int | str = int(raw_id) if raw_id.isdigit() else raw_id
        scenarios.append(
            {
                "id": question_id,
                "category": str(row.get("category", "Lainnya")).strip(),
                "question": str(row.get("question", "")).strip(),
                "options": {
                    "A": {
                        "text": str(row.get("opt_a_text", "")).strip(),
                        "points": int(row.get("opt_a_points", 2)),
                    },
                    "B": {
                        "text": str(row.get("opt_b_text", "")).strip(),
                        "points": int(row.get("opt_b_points", 1)),
                    },
                    "C": {
                        "text": str(row.get("opt_c_text", "")).strip(),
                        "points": int(row.get("opt_c_points", 0)),
                    },
                },
            }
        )
    return scenarios


QUESTIONS: list[dict] = load_scenarios_from_csv(silent=True)

RECOMMENDATIONS: dict[str, str] = {
    "Password Security": (
        "Gunakan kata sandi yang panjang dan unik untuk setiap akun. "
        "Simpan kata sandi menggunakan password manager yang terlindungi "
        "dan hindari menyimpan catatan di tempat yang mudah diakses orang lain."
    ),
    "Multi-Factor Authentication (MFA)": (
        "Aktifkan MFA pada seluruh akun penting yang mendukungnya. "
        "Jangan menyetujui permintaan login yang tidak kamu lakukan "
        "dan periksa aktivitas akun melalui aplikasi atau situs resmi."
    ),
    "Software Update": (
        "Pasang pembaruan keamanan dari sumber resmi sesegera mungkin. "
        "Aktifkan pembaruan otomatis atau buat jadwal pemeriksaan rutin "
        "agar aplikasi tetap mendapatkan perlindungan terbaru."
    ),
    "Data Backup": (
        "Buat salinan tugas secara berkala di cloud atau media penyimpanan "
        "terpisah dari perangkat utama. Uji pemulihan dengan membuka "
        "salinan tersebut untuk memastikan file dapat digunakan kembali."
    ),
    "Message Security": (
        "Periksa alamat tautan dan jenis lampiran sebelum membukanya. "
        "Jika menerima pesan atau lampiran yang tidak terduga, "
        "konfirmasikan kepada pengirim melalui jalur komunikasi lain."
    ),
}
