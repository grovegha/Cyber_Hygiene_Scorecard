"""
Modul Penyimpanan Laporan, Log Anonim CSV, & Integrasi Permission Linux
Penanggung Jawab: Ryamizard Novriyanto (Linux Integration) & Galang Rovegha Putera

Aturan sesuai Proposal Mini PBL & Panduan Sprint 1:
- Membuat direktori `reports/` jika belum tersedia.
- Mencatat hasil setiap interaksi ke berkas log anonim `reports/hasil.csv` (mode append "a")
  dengan kode peserta anonim (P01, P02, ...) tanpa nama, NIM, atau data pribadi untuk bahan
  User Testing Sprint 2 serta pengolahan perintah Linux (`grep`, `wc -l`, `sha256sum`).
- Menyimpan ringkasan lengkap penilaian ke file `.txt` TANPA identitas/jawaban sensitif.
- Mengatur hak akses berkas menjadi terbatas (`chmod 600` / `0o600` di Linux)
  agar pengguna lain di sistem tidak dapat membaca laporan secara sembarangan.
"""

from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent


def _format_clean_number(value: float | int) -> str:
    numeric = float(value)
    if numeric.is_integer():
        return str(int(numeric))
    return f"{numeric:.1f}"


def append_anonymous_log(
    participant_code: str,
    final_score: float | int,
    classification: str,
    lowest_categories: list[str],
    log_path: str = "reports/hasil.csv",
) -> str:
    """
    Menambahkan satu baris rekap anonim (`peserta,skor_akhir,kategori,area_terlemah`)
    ke berkas `reports/hasil.csv` menggunakan mode append ("a") dan izin `chmod 600`.
    """
    target_file = Path(log_path)
    if not target_file.is_absolute():
        target_file = _REPO_ROOT / target_file
    target_file.parent.mkdir(parents=True, exist_ok=True)

    weakest_field = ";".join(lowest_categories) if lowest_categories else "-"
    row_fields = [
        participant_code.strip().upper(),
        _format_clean_number(final_score),
        classification.strip(),
        weakest_field,
    ]

    with open(target_file, mode="a", encoding="utf-8") as log_file:
        log_file.write(",".join(row_fields) + "\n")

    os.chmod(target_file, 0o600)
    return str(target_file)


def save_assessment_report(report_content: str, reports_dir: str = "reports") -> str:
    """Menyimpan ringkasan penilaian ke file TXT dan menerapkan permission 600 di Linux."""
    target_dir = Path(reports_dir)
    if not target_dir.is_absolute():
        target_dir = _REPO_ROOT / target_dir
    target_dir.mkdir(parents=True, exist_ok=True)  # setara: mkdir -p reports

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    for attempt in range(100):
        suffix = "" if attempt == 0 else f"_{attempt}"
        filepath = target_dir / f"scorecard_{timestamp}{suffix}.txt"
        try:
            # Disini saya buat langsung berizin 600 dan tidak timpa file lama
            fd = os.open(filepath, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            break
        except FileExistsError:
            continue
    else:
        raise FileExistsError("Gagal membuat nama file laporan yang unik.")

    with os.fdopen(fd, "w", encoding="utf-8") as report_file:
        report_file.write(report_content.rstrip() + "\n")

    os.chmod(filepath, 0o600)  # penegasan eksplisit (setara: chmod 600 <file>)
    return str(filepath)
