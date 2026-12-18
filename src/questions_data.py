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
    Membaca skenario dari CSV.
    Baris yang rusak akan dilewati dengan peringatan.
    """

    target_path = Path(csv_path)
    if not target_path.is_absolute():
        target_path = _REPO_ROOT / target_path

    required_columns = [
        "id",
        "category",
        "question",
        "opt_a_text",
        "opt_a_points",
        "opt_b_text",
        "opt_b_points",
        "opt_c_text",
        "opt_c_points",
    ]

    try:
        with open(
            target_path,
            mode="r",
            encoding="utf-8",
            newline=""
        ) as csv_file:
            reader = csv.DictReader(csv_file)

            if not reader.fieldnames or not all(
                column in reader.fieldnames
                for column in required_columns
            ):
                if not silent:
                    print("[ERROR] Format kolom CSV tidak sesuai.")
                return []

            rows = list(reader)

    except FileNotFoundError:
        if not silent:
            print(f"[ERROR] Berkas skenario tidak ditemukan: {target_path}")
        return []

    except (OSError, UnicodeError, csv.Error) as error:
        if not silent:
            print(f"[ERROR] Gagal membaca berkas CSV: {error}")
        return []

    scenarios: list[dict] = []

    for index, row in enumerate(rows, start=2):
        try:
            if None in row or any(
                column not in row or row[column] is None
                for column in required_columns
            ):
                raise ValueError("Kolom CSV kurang atau tidak lengkap")

            points = {}
            for option, column in [
                ("A", "opt_a_points"),
                ("B", "opt_b_points"),
                ("C", "opt_c_points"),
            ]:
                value = row[column].strip()

                if not value:
                    raise ValueError(f"Poin pilihan {option} kosong")

                points[option] = int(value)

            raw_id = str(row.get("id", index - 1)).strip()
            question_id = (
                int(raw_id) if raw_id.isdigit()
                else raw_id or index - 1
            )

            scenarios.append({
                "id": question_id,
                "category": str(row["category"]).strip(),
                "question": str(row["question"]).strip(),
                "options": {
                    "A": {
                        "text": str(row["opt_a_text"]).strip(),
                        "points": points["A"],
                    },
                    "B": {
                        "text": str(row["opt_b_text"]).strip(),
                        "points": points["B"],
                    },
                    "C": {
                        "text": str(row["opt_c_text"]).strip(),
                        "points": points["C"],
                    },
                },
            })

        except (ValueError, TypeError, AttributeError) as error:
            if not silent:
                print(
                    f"[WARNING] Baris CSV {index} dilewati: {error}"
                )
            continue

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
