"""
Modul Penyimpanan Laporan & Integrasi Permission Linux
Penanggung Jawab: Ryamizard Novriyanto (Linux Integration) & Galang Rovegha Putera

Aturan sesuai Proposal Mini PBL:
- Membuat direktori `reports/` jika belum tersedia.
- Menyimpan ringkasan hasil penilaian ke file `.txt` TANPA identitas/jawaban sensitif.
- Mengatur hak akses file laporan menjadi terbatas (`chmod 600` / `0o600` di Linux)
  agar pengguna lain di sistem tidak dapat membaca laporan secara sembarangan.
"""

import os
from datetime import datetime
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parent.parent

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
