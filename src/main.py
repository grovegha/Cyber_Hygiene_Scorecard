"""
Modul Utama CLI (Entry Point) — Cyber Hygiene Scorecard
Penanggung Jawab: Galang Rovegha Putera (Python Application Developer)

Alur Utama Program (Sesuai Analisis IPO, Flowchart Proposal, & Panduan Sprint 1):
1. Menampilkan sambutan aplikasi, disclaimer privasi, & menu utama `while True` (1=Mulai, 0=Keluar).
2. Meminta dan memvalidasi kode peserta anonim (`P01`, `P02`, ... — menolak nama asli/NIM).
3. Membaca skenario pertanyaan dari berkas eksternal `skenario.csv` via `questions_data.py`.
4. Memvalidasi input pilihan (A/B/C) menggunakan perulangan `while` (anti-crash).
5. Mengoper akumulasi poin ke fungsi kalkulasi & klasifikasi di `scoring.py`.
6. Menampilkan feedback 3-bagian:
   - Hasil  : Total poin, skor akhir, kategori hasil, & rincian skor 5 kategori.
   - Alasan : Jawaban skenario mana yang membuat kategori prioritas menjadi lemah.
   - Saran  : Tindakan aman spesifik (mendukung skor terendah seri / multi-lowest tie).
7. Mencatat hasil interaksi secara otomatis ke log anonim `reports/hasil.csv` (mode append)
   serta menawarkan konfirmasi (Y/N) untuk menyimpan laporan TXT lengkap (`chmod 600`).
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

from src.questions_data import (
    DEFAULT_SCENARIO_CSV,
    OPTION_QUALITY_LABELS,
    RECOMMENDATIONS,
    load_scenarios_from_csv,
)
from src.report_linux import append_anonymous_log, save_assessment_report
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
    print("skenario singkat pada 5 kategori keamanan siber.")
    print()
    print("[PRIVASI & KEAMANAN]")
    print("Aplikasi ini murni bersifat edukatif. Program TIDAK PERNAH meminta")
    print("password asli, kode OTP, PIN, token, maupun nama/NIM pengguna.")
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
            f"Silakan ketik salah satu pilihan ({choices_label})."
        )


def is_valid_participant_code(code: str) -> bool:
    """
    Memeriksa apakah kode peserta sesuai format anonim P01..P999
    (diawali 'P', panjang 3-4 karakter, diikuti angka >= 1; menolak nama atau NIM).
    """
    cleaned = code.strip().upper()
    return (
        3 <= len(cleaned) <= 4
        and cleaned.startswith("P")
        and cleaned[1:].isdigit()
        and int(cleaned[1:]) >= 1
    )


def prompt_participant_code() -> str:
    """Meminta dan memvalidasi kode peserta anonim (P01, P02, ...)."""
    while True:
        raw_code = input("Kode peserta anonim (P01, P02, ...): ")
        cleaned = raw_code.strip().upper()
        if is_valid_participant_code(cleaned):
            return cleaned
        print("  [!] Pakai kode anonim seperti P01 atau P02, bukan nama atau NIM.")


def collect_answers(
    questions: list[dict],
) -> tuple[int, dict[str, int], dict[str, int], list[dict]]:
    """
    Menampilkan daftar pertanyaan dari berkas skenario, memvalidasi jawaban A/B/C,
    serta mengakumulasikan poin total, poin per kategori, poin maksimum per kategori,
    dan riwayat jawaban untuk penjelasan alasan feedback.
    """
    initial_categories = list(RECOMMENDATIONS.keys()) or list(DEFAULT_CATEGORIES)
    category_points: dict[str, int] = {category: 0 for category in initial_categories}
    category_max_points: dict[str, int] = {
        category: 0 for category in initial_categories
    }
    answer_records: list[dict] = []
    total_points = 0
    total_questions = len(questions)

    for index, item in enumerate(questions, start=1):
        q_id = item.get("id", index)
        category = item.get("category", "Lainnya")
        question_text = item.get("question", "")
        raw_options = item.get("options", {})

        if category not in category_points:
            category_points[category] = 0
            category_max_points[category] = 0

        options_map: dict[str, dict] = {
            str(key).strip().upper(): value for key, value in raw_options.items()
        }
        valid_keys = tuple(options_map.keys())
        question_max = max(
            (int(opt.get("points", 0)) for opt in options_map.values()),
            default=2,
        )

        print(f"\n[Skenario Q{q_id} - {index}/{total_questions}] Kategori: {category}")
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
        category_max_points[category] += question_max
        answer_records.append(
            {
                "id": q_id,
                "category": category,
                "choice": selected_key,
                "points": points,
                "max_points": question_max,
                "option_text": options_map[selected_key].get("text", ""),
            }
        )

    # Hapus kategori bawaan yang sama sekali tidak memiliki soal di berkas CSV
    active_points = {
        cat: pts
        for cat, pts in category_points.items()
        if category_max_points.get(cat, 0) > 0
    }
    active_max = {
        cat: m_pts for cat, m_pts in category_max_points.items() if m_pts > 0
    }
    return total_points, active_points, active_max, answer_records


def _build_weakness_reasons(
    category: str,
    answer_records: list[dict],
) -> str:
    """Merangkum jawaban skenario yang membuat suatu kategori memperoleh skor rendah."""
    category_answers = [
        rec for rec in answer_records if rec.get("category") == category
    ]
    weak_items = [
        rec for rec in category_answers if rec["points"] < rec["max_points"]
    ]

    if not weak_items:
        return "Seluruh skenario pada kategori ini sudah dijawab dengan kebiasaan aman."

    parts = []
    for rec in weak_items:
        quality = OPTION_QUALITY_LABELS.get(rec["points"], f"{rec['points']} poin")
        parts.append(f"Q{rec['id']} dijawab {rec['choice']} ({quality})")
    return "; ".join(parts)


def build_report_content(
    participant_code: str,
    total_points: int,
    max_total_points: int,
    final_score: float,
    classification: str,
    category_points: dict[str, int],
    category_max_points: dict[str, int],
    category_scores: dict[str, float],
    lowest_categories: list[str],
    recommendations: dict[str, str],
    answer_records: list[dict] | None = None,
    generated_at: str | None = None,
) -> str:
    """
    Menyusun feedback 3-bagian (Hasil, Alasan, Saran) berformat teks bersih dan anonim
    (hanya memuat kode P01/P02 tanpa identitas asli) untuk layar & laporan TXT.
    """
    timestamp_str = generated_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    records = answer_records or []
    lines = [
        LINE_DOUBLE,
        "           RINGKASAN HASIL CYBER HYGIENE SCORECARD",
        LINE_DOUBLE,
        f"Kode Peserta    : {participant_code} (Anonim - Bebas Nama & NIM)",
        f"Waktu Evaluasi  : {timestamp_str}",
        LINE_SINGLE,
        "[1. HASIL PENILAIAN]",
        f"Total Poin      : {total_points} / {max_total_points}",
        f"Skor Akhir      : {format_score(final_score)} / 100",
        f"Kategori Hasil  : {classification}",
        "",
        "Rincian Skor per Kategori:",
    ]

    for category, cat_score in category_scores.items():
        raw_pts = category_points.get(category, 0)
        max_cat_pts = category_max_points.get(category, 4)
        lines.append(
            f"  - {category:<34}: {format_score(cat_score):>3}%  "
            f"(Poin: {raw_pts}/{max_cat_pts})"
        )

    lines.append(LINE_SINGLE)
    lines.append("[2. ALASAN & 3. SARAN TINDAKAN AMAN PRIORITAS]")

    if lowest_categories:
        min_score_val = min(category_scores[cat] for cat in lowest_categories)
        if min_score_val >= 100:
            lines.append(
                "  Seluruh kategori telah mencapai skor maksimal (100%)!"
            )
            lines.append(
                "  Pertahankan kebiasaan aman Anda pada seluruh aspek berikut:"
            )
        elif len(lowest_categories) > 1:
            lines.append(
                f"  Terdeteksi {len(lowest_categories)} area terlemah dengan skor "
                f"terendah seri ({format_score(min_score_val)}%):"
            )
        else:
            lines.append(
                f"  Area terlemah prioritas utama "
                f"({lowest_categories[0]} - {format_score(min_score_val)}%):"
            )

        for category in lowest_categories:
            reason_text = _build_weakness_reasons(category, records)
            advice = recommendations.get(category, "").strip()
            if not advice:
                advice = (
                    "Tingkatkan kebiasaan keamanan pada aspek ini secara konsisten."
                )
            lines.append(f"  * [{category} - {format_score(category_scores[category])}%]")
            lines.append(f"    Alasan : {reason_text}")
            lines.append(f"    Saran  : {advice}")
    else:
        lines.append("  Tidak ada rekomendasi khusus yang perlu ditampilkan.")

    lines.append(LINE_DOUBLE)
    return "\n".join(lines)


def prompt_save_confirmation() -> bool:
    """Meminta konfirmasi penyimpanan laporan TXT lengkap (Y/N) dari pengguna."""
    choice = prompt_valid_choice(
        ("Y", "N"),
        "\nSimpan laporan lengkap (.txt, chmod 600) ke folder 'reports/'? (Y/N): ",
    )
    return choice == "Y"


def run_assessment_session(scenario_path: Path = DEFAULT_SCENARIO_CSV) -> int:
    """Menjalankan satu sesi evaluasi utuh mulai dari baca berkas CSV hingga catat log."""
    questions = load_scenarios_from_csv(scenario_path)
    if not questions:
        print(
            f"\n[ERROR] Tidak ada skenario yang dapat dimuat dari '{scenario_path.name}'."
        )
        return 1

    print(
        f"\n[INFO] Berhasil memuat {len(questions)} skenario dari berkas "
        f"'{scenario_path.name}'."
    )
    participant_code = prompt_participant_code()
    total_points, category_points, category_max_points, answer_records = (
        collect_answers(questions)
    )

    max_total_points = sum(category_max_points.values())
    category_scores = calculate_category_scores(category_points)
    for cat, max_pts in category_max_points.items():
        if max_pts > 0 and max_pts != 4:
            category_scores[cat] = round((category_points[cat] / max_pts) * 100, 2)
    final_score = (
        calculate_final_score(total_points)
        if max_total_points == 20
        else round((total_points / max_total_points) * 100, 2)
    )
    classification = classify_score(final_score)
    lowest_categories = get_lowest_categories(category_scores)

    report_content = build_report_content(
        participant_code=participant_code,
        total_points=total_points,
        max_total_points=max_total_points,
        final_score=final_score,
        classification=classification,
        category_points=category_points,
        category_max_points=category_max_points,
        category_scores=category_scores,
        lowest_categories=lowest_categories,
        recommendations=RECOMMENDATIONS,
        answer_records=answer_records,
    )

    print()
    print(report_content)

    try:
        csv_log_path = append_anonymous_log(
            participant_code=participant_code,
            final_score=final_score,
            classification=classification,
            lowest_categories=lowest_categories,
        )
        print(f"\n[LOG ANONIM] Hasil {participant_code} tercatat ke: {csv_log_path}")
    except OSError as err:
        print(f"\n[ERROR] Gagal mencatat log anonim CSV: {err}")

    if prompt_save_confirmation():
        try:
            saved_path = save_assessment_report(report_content)
            print(f"[BERHASIL] Laporan TXT tersimpan di: {saved_path} (chmod 600)")
        except OSError as err:
            print(f"\n[ERROR] Gagal menyimpan berkas laporan TXT: {err}")
            return 1
    else:
        print("[INFO] Laporan TXT tambahan dilewati (rekap CSV anonim tetap tercatat).")

    return 0


def main() -> int:
    """Fungsi utama pengendali menu perulangan while True Cyber Hygiene Scorecard."""
    display_banner()

    while True:
        print("\n== Menu Cyber Hygiene Scorecard ==")
        try:
            menu_choice = prompt_valid_choice(
                ("1", "0"),
                "1) Mulai Evaluasi   0) Keluar   Pilih (1/0): ",
            )
        except (KeyboardInterrupt, EOFError):
            print("\n\n[INFO] Program ditutup oleh pengguna. Sampai jumpa!")
            return 130

        if menu_choice == "0":
            print("[INFO] Terima kasih telah menggunakan Cyber Hygiene Scorecard!")
            return 0

        try:
            run_assessment_session()
        except (KeyboardInterrupt, EOFError):
            print("\n\n[INFO] Sesi evaluasi dibatalkan. Kembali ke menu utama.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
