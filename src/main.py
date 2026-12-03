"""
Modul Utama CLI (Entry Point) — Cyber Hygiene Scorecard
Penanggung Jawab: Galang Rovegha Putera (Python Application Developer)

Alur Utama Program (Sesuai Analisis IPO & Flowchart Proposal Mini PBL):
1. Menampilkan sambutan aplikasi & disclaimer privasi (tanpa input data sensitif).
2. Menampilkan 10 pertanyaan skenario satu per satu dari `questions_data.py`.
3. Memvalidasi input pilihan (A/B/C) menggunakan perulangan `while` (anti-crash).
4. Mengoper akumulasi poin ke fungsi kalkulasi & klasifikasi di `scoring.py`.
5. Menampilkan skor akhir, rincian 5 kategori, klasifikasi, & rekomendasi prioritas
   (mendukung kondisi skor terendah seri / multi-lowest tie).
6. Menawarkan konfirmasi (Y/N) untuk menyimpan laporan TXT anonim via `report_linux.py`.
"""

from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

# Pastikan root repositori masuk ke sys.path agar eksekusi via
# `python3 src/main.py` maupun `python3 -m src.main` berjalan konsisten di Linux.
_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from src.questions_data import QUESTIONS, RECOMMENDATIONS
from src.report_linux import save_assessment_report
from src.scoring import (
    calculate_category_scores,
    calculate_final_score,
    classify_score,
    get_lowest_categories,
)

DEFAULT_CATEGORIES = (
    "Password Security",
    "Multi-Factor Authentication (MFA)",
    "Software Update",
    "Data Backup",
    "Message Security",
)

LINE_DOUBLE = "=" * 68
LINE_SINGLE = "-" * 68


def format_score(score: float | int) -> str:
    """Memformat angka skor agar tampil rapi (tanpa '.0' jika bernilai bulat)."""
    numeric = float(score)
    if numeric.is_integer():
        return str(int(numeric))
    return f"{numeric:.1f}"


def display_banner() -> None:
    """Menampilkan header pembuka aplikasi beserta jaminan privasi pengguna."""
    print(LINE_DOUBLE)
    print("                  CYBER HYGIENE SCORECARD (CLI)")
    print("         Kelompok 04 (WARRGA BULAN) - RKS Polibatam 2026")
    print(LINE_DOUBLE)
    print("Evaluasi mandiri kebiasaan keamanan digital harian Anda melalui")
    print("10 skenario singkat pada 5 kategori keamanan siber.")
    print()
    print("[PRIVASI & KEAMANAN]")
    print("Aplikasi ini murni bersifat edukatif. Program TIDAK PERNAH meminta")
    print("password asli, kode OTP, PIN, token, maupun data pribadi sensitif.")
    print(LINE_SINGLE)


def prompt_valid_choice(valid_choices: tuple[str, ...], prompt_text: str) -> str:
    """
    Membaca dan memvalidasi masukan pengguna menggunakan perulangan while.
    Menolak input di luar opsi valid tanpa menghentikan program (anti-crash).
    """
    normalized_valid = tuple(choice.upper() for choice in valid_choices)
    choices_label = "/".join(normalized_valid)

    while True:
        raw_input = input(prompt_text)
        cleaned = raw_input.strip().upper()
        if cleaned in normalized_valid:
            return cleaned
        print(
            f"  [!] Masukan '{raw_input.strip()}' tidak valid. "
            f"Silakan ketik salah satu huruf ({choices_label})."
        )


def collect_answers(questions: list[dict]) -> tuple[int, dict[str, int]]:
    """
    Menampilkan daftar pertanyaan secara berurutan, memvalidasi jawaban A/B/C,
    dan mengakumulasikan total poin serta poin per kategori.
    """
    initial_categories = list(RECOMMENDATIONS.keys()) or list(DEFAULT_CATEGORIES)
    category_points: dict[str, int] = {category: 0 for category in initial_categories}
    total_points = 0
    total_questions = len(questions)

    for index, item in enumerate(questions, start=1):
        category = item.get("category", "Lainnya")
        question_text = item.get("question", "")
        raw_options = item.get("options", {})

        if category not in category_points:
            category_points[category] = 0

        # Normalisasi huruf kunci opsi (A/B/C) agar konsisten huruf kapital
        options_map: dict[str, dict] = {
            str(key).strip().upper(): value for key, value in raw_options.items()
        }
        valid_keys = tuple(options_map.keys())

        print(f"\n[Pertanyaan {index}/{total_questions}] Kategori: {category}")
        print(f"{question_text}")
        for key in valid_keys:
            option_text = options_map[key].get("text", "")
            print(f"  {key}. {option_text}")

        selected_key = prompt_valid_choice(
            valid_keys,
            f"Pilihan jawaban Anda ({'/'.join(valid_keys)}): ",
        )
        points = int(options_map[selected_key].get("points", 0))
        total_points += points
        category_points[category] += points

    return total_points, category_points


def build_report_content(
    total_points: int,
    max_total_points: int,
    final_score: float,
    classification: str,
    category_points: dict[str, int],
    category_scores: dict[str, float],
    lowest_categories: list[str],
    recommendations: dict[str, str],
    generated_at: str | None = None,
) -> str:
    """
    Menyusun ringkasan hasil evaluasi berformat teks bersih dan 100% anonim
    (tanpa identitas pengguna maupun kredensial sensitif) untuk layar & laporan TXT.
    """
    timestamp_str = generated_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        LINE_DOUBLE,
        "           RINGKASAN HASIL CYBER HYGIENE SCORECARD",
        LINE_DOUBLE,
        f"Waktu Evaluasi  : {timestamp_str}",
        "Status Privasi  : Anonim (Bebas Identitas & Data Sensitif)",
        LINE_SINGLE,
        f"Total Poin      : {total_points} / {max_total_points}",
        f"Skor Akhir      : {format_score(final_score)} / 100",
        f"Kategori Hasil  : {classification}",
        LINE_SINGLE,
        "RINCIAN SKOR PER KATEGORI:",
    ]

    for category, cat_score in category_scores.items():
        raw_pts = category_points.get(category, 0)
        lines.append(
            f"  - {category:<34}: {format_score(cat_score):>3} / 100  (Poin: {raw_pts}/4)"
        )

    lines.append(LINE_SINGLE)
    lines.append("REKOMENDASI TINDAKAN AMAN PRIORITAS:")

    if lowest_categories:
        min_score_val = min(category_scores[cat] for cat in lowest_categories)
        if min_score_val >= 100:
            lines.append(
                "  Seluruh kategori telah mencapai skor maksimal (100/100)!"
            )
            lines.append(
                "  Pertahankan kebiasaan aman Anda pada seluruh aspek berikut:"
            )
        elif len(lowest_categories) > 1:
            lines.append(
                f"  Terdeteksi {len(lowest_categories)} aspek terlemah dengan skor "
                f"terendah seri ({format_score(min_score_val)}/100):"
            )
        else:
            lines.append(
                f"  Aspek prioritas utama dengan skor terendah "
                f"({format_score(min_score_val)}/100):"
            )

        for category in lowest_categories:
            advice = recommendations.get(category, "").strip()
            if not advice:
                advice = (
                    "Tingkatkan kebiasaan keamanan pada aspek ini secara konsisten."
                )
            lines.append(f"  * [{category}]")
            lines.append(f"    Saran: {advice}")
    else:
        lines.append("  Tidak ada rekomendasi khusus yang perlu ditampilkan.")

    lines.append(LINE_DOUBLE)
    return "\n".join(lines)


def prompt_save_confirmation() -> bool:
    """Meminta konfirmasi penyimpanan laporan lokal (Y/N) dari pengguna."""
    choice = prompt_valid_choice(
        ("Y", "N"),
        "\nSimpan ringkasan laporan ke berkas lokal 'reports/'? (Y/N): ",
    )
    return choice == "Y"


def main() -> int:
    """Fungsi utama pengendali alur interaktif Cyber Hygiene Scorecard."""
    display_banner()

    if not QUESTIONS:
        print("\n[INFO] Bank pertanyaan di 'src/questions_data.py' masih kosong.")
        print("       Menunggu pengisian 10 pertanyaan skenario oleh tim riset.")
        return 0

    try:
        total_points, category_points = collect_answers(QUESTIONS)
    except (KeyboardInterrupt, EOFError):
        print("\n\n[INFO] Sesi evaluasi dihentikan oleh pengguna. Sampai jumpa!")
        return 130

    category_scores = calculate_category_scores(category_points)
    final_score = calculate_final_score(total_points)
    classification = (
        classify_score(final_score) if final_score is not None else None
    )
    lowest_categories = (
        get_lowest_categories(category_scores)
        if category_scores is not None
        else None
    )

    if (
        category_scores is None
        or final_score is None
        or classification is None
        or lowest_categories is None
    ):
        print(f"\n[INFO] Jawaban berhasil dikumpulkan (Total Poin: {total_points}/20).")
        print("       Modul kalkulasi di 'src/scoring.py' belum diimplementasikan.")
        return 0

    max_total_points = len(QUESTIONS) * 2
    report_content = build_report_content(
        total_points=total_points,
        max_total_points=max_total_points,
        final_score=final_score,
        classification=classification,
        category_points=category_points,
        category_scores=category_scores,
        lowest_categories=lowest_categories,
        recommendations=RECOMMENDATIONS,
    )

    print()
    print(report_content)

    try:
        wants_to_save = prompt_save_confirmation()
    except (KeyboardInterrupt, EOFError):
        print("\n\n[INFO] Konfirmasi dibatalkan. Laporan tidak disimpan.")
        return 130

    if wants_to_save:
        try:
            saved_path = save_assessment_report(report_content)
        except OSError as err:
            print(f"\n[ERROR] Gagal menyimpan berkas laporan: {err}")
            return 1

        if saved_path:
            print(f"\n[BERHASIL] Laporan anonim tersimpan di: {saved_path}")
            print("           Izin akses berkas diset ke mode terbatas (chmod 600).")
            print("           Gunakan `ls -l reports/` & `cat` di Linux untuk verifikasi.")
        else:
            print(
                "\n[INFO] Fungsi penyimpanan di 'src/report_linux.py' "
                "belum diimplementasikan/digabungkan."
            )
    else:
        print(
            "\n[INFO] Laporan tidak disimpan. "
            "Terima kasih telah mengevaluasi kebiasaan keamanan digital Anda!"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
