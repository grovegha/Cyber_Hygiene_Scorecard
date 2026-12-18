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

from __future__ import annotations                                                      #aktifkan evaluasi anotasi tipe modern di Python

import sys                                                                              #impor modul "sys" untuk pengaturan path dan kode keluar program
from datetime import datetime                                                           #impor kelas "datetime" untuk mengambil waktu evaluasi saat ini
from pathlib import Path                                                                #impor kelas "Path" untuk mengelola alamat folder dan file

_REPO_ROOT = Path(__file__).resolve().parent.parent                                     #baris ini mengambil alamat folder utama repositori lalu menyimpannya dalam variabel "_REPO_ROOT"
if str(_REPO_ROOT) not in sys.path:                                                     #baris ini merupakan ketentuan jika "_REPO_ROOT" belum ada di dalam "sys.path" maka:
    sys.path.insert(0, str(_REPO_ROOT))                                                 #tambahkan "_REPO_ROOT" ke urutan pertama "sys.path" agar impor modul "src" selalu konsisten

from src.questions_data import (                                                        #impor konstanta skenario, label kualitas, rekomendasi, dan fungsi pembaca CSV dari "src.questions_data"
    DEFAULT_SCENARIO_CSV,
    OPTION_QUALITY_LABELS,
    RECOMMENDATIONS,
    load_scenarios_from_csv,
)
from src.report_linux import append_anonymous_log, save_assessment_report               #impor fungsi pencatat log anonim CSV dan penyimpan laporan TXT dari "src.report_linux"
from src.scoring import (                                                               #impor fungsi perhitungan skor, klasifikasi, dan pencari kategori terendah dari "src.scoring"
    calculate_category_scores,
    calculate_final_score,
    classify_score,
    get_lowest_categories,
)

DEFAULT_CATEGORIES = (                                                                  #baris ini menyimpan tuple berisi 5 kategori bawaan keamanan siber dalam variabel "DEFAULT_CATEGORIES"
    "Password Security",
    "Multi-Factor Authentication (MFA)",
    "Software Update",
    "Data Backup",
    "Message Security",
)

LINE_DOUBLE = "=" * 68                                                                  #baris ini membuat garis pembatas ganda sepanjang 68 karakter dalam variabel "LINE_DOUBLE"
LINE_SINGLE = "-" * 68                                                                  #baris ini membuat garis pembatas tunggal sepanjang 68 karakter dalam variabel "LINE_SINGLE"


def format_score(score: float | int) -> str:                                            #baris ini membuat fungsi "format_score" dengan parameter "score" untuk merapikan tampilan angka skor
    """Memformat angka skor agar tampil rapi (tanpa '.0' jika bernilai bulat)."""
    numeric = float(score)                                                              #ubah nilai "score" menjadi tipe float lalu simpan dalam variabel "numeric"
    if numeric.is_integer():                                                            #baris ini merupakan ketentuan jika nilai "numeric" berupa bilangan bulat maka:
        return str(int(numeric))                                                        #ubah "numeric" ke integer lalu string tanpa ".0" dan kembalikan hasilnya
    return f"{numeric:.1f}"                                                             #kembalikan "numeric" dalam format string dengan 1 angka di belakang koma


def display_banner() -> None:                                                           #baris ini membuat fungsi "display_banner" untuk menampilkan judul aplikasi dan pesan privasi
    """Menampilkan header pembuka aplikasi beserta jaminan privasi pengguna."""
    print(LINE_DOUBLE)                                                                  #tampilkan garis pembatas ganda bagian atas
    print("                  CYBER HYGIENE SCORECARD (CLI)")                            #tampilkan nama aplikasi di terminal
    print("         Kelompok 01 (WARRGA BULAN) - RKS Polibatam 2026")                   #tampilkan identitas kelompok dan prodi
    print(LINE_DOUBLE)                                                                  #tampilkan garis pembatas ganda penutup judul
    print("Evaluasi mandiri kebiasaan keamanan digital harian Anda melalui")            #tampilkan deskripsi singkat baris pertama
    print("skenario singkat pada 5 kategori keamanan siber.")                           #tampilkan deskripsi singkat baris kedua
    print()                                                                             #tampilkan baris kosong sebagai pemisah
    print("[PRIVASI & KEAMANAN]")                                                       #tampilkan subjudul jaminan privasi
    print("Aplikasi ini murni bersifat edukatif. Program TIDAK PERNAH meminta")         #tampilkan penjelasan sifat edukatif aplikasi
    print("password asli, kode OTP, PIN, token, maupun nama/NIM pengguna.")             #tampilkan penegasan bahwa program tidak meminta data pribadi sensitif
    print(LINE_SINGLE)                                                                  #tampilkan garis pembatas tunggal penutup banner


def prompt_valid_choice(valid_choices: tuple[str, ...], prompt_text: str) -> str:       #baris ini membuat fungsi "prompt_valid_choice" untuk meminta dan memvalidasi pilihan teks dari pengguna
    """
    Membaca dan memvalidasi masukan pengguna menggunakan perulangan while.
    Menolak input di luar opsi valid tanpa menghentikan program (anti-crash).
    """
    normalized_valid = tuple(choice.upper() for choice in valid_choices)                #ubah semua opsi pada "valid_choices" ke huruf kapital lalu simpan dalam "normalized_valid"
    choices_label = "/".join(normalized_valid)                                          #gabungkan isi "normalized_valid" dengan pemisah "/" lalu simpan dalam "choices_label"

    while True:                                                                         #baris ini membuat perulangan terus-menerus sampai pengguna mengetik pilihan yang sah
        raw_input = input(prompt_text)                                                  #baca input mentah dari pengguna sesuai "prompt_text" lalu simpan dalam "raw_input"
        cleaned = raw_input.strip().upper()                                             #hapus spasi di tepi dan ubah "raw_input" ke huruf kapital lalu simpan dalam "cleaned"
        if cleaned in normalized_valid:                                                 #baris ini merupakan ketentuan jika "cleaned" ada di dalam "normalized_valid" maka:
            return cleaned                                                              #kembalikan nilai "cleaned" dan hentikan perulangan
        print(                                                                          #tampilkan pesan kesalahan jika pilihan tidak valid lalu ulangi permintaan input
            f"  [!] Masukan '{raw_input.strip()}' tidak valid. "
            f"Silakan ketik salah satu pilihan ({choices_label})."
        )


def prompt_valid_menu_number(                                                           #baris ini membuat fungsi "prompt_valid_menu_number" untuk memvalidasi input angka menu dengan try/except
    valid_numbers: tuple[int, ...],
    prompt_text: str,
) -> int:
    """
    Membaca dan memvalidasi masukan angka menu menggunakan try/except ValueError.
    Menolak masukan kosong, teks, simbol, atau angka di luar opsi valid tanpa crash.
    """
    options_label = "/".join(str(num) for num in valid_numbers)                         #ubah tiap angka di "valid_numbers" ke string lalu gabungkan dengan "/" dalam "options_label"

    while True:                                                                         #baris ini membuat perulangan terus-menerus sampai pengguna memasukkan angka menu yang sah
        raw_input = input(prompt_text)                                                  #baca input mentah pengguna lalu simpan dalam variabel "raw_input"
        cleaned = raw_input.strip()                                                     #hapus spasi di awal dan akhir "raw_input" lalu simpan dalam "cleaned"
        if not cleaned or not cleaned.isascii():                                        #baris ini merupakan ketentuan jika "cleaned" kosong atau mengandung karakter non-ASCII maka:
            print(                                                                      #tampilkan pesan peringatan bahwa masukan bukan angka valid
                f"  [!] Masukan '{cleaned}' bukan angka yang valid. "
                f"Silakan ketik angka ({options_label})."
            )
            continue                                                                    #lompat ke awal perulangan while untuk meminta input ulang

        try:                                                                            #coba ubah isi "cleaned" menjadi bilangan bulat (integer)
            choice_num = int(cleaned)                                                   #konversi "cleaned" ke integer lalu simpan dalam variabel "choice_num"
        except ValueError:                                                              #tangkap error "ValueError" jika "cleaned" berisi huruf atau simbol agar program tidak crash
            print(                                                                      #tampilkan pesan peringatan bahwa masukan bukan angka
                f"  [!] Masukan '{cleaned}' bukan angka. "
                f"Silakan ketik angka ({options_label})."
            )
            continue                                                                    #lompat ke awal perulangan while untuk meminta input ulang

        if choice_num in valid_numbers:                                                 #baris ini merupakan ketentuan jika "choice_num" termasuk dalam "valid_numbers" maka:
            return choice_num                                                           #kembalikan nilai "choice_num" sebagai pilihan menu yang sah

        print(                                                                          #tampilkan pesan peringatan jika angka berada di luar daftar menu yang tersedia
            f"  [!] Angka '{choice_num}' di luar pilihan yang tersedia. "
            f"Silakan pilih ({options_label})."
        )


def is_valid_participant_code(code: str) -> bool:                                       #baris ini membuat fungsi "is_valid_participant_code" untuk memeriksa keabsahan format kode anonim P01..P999
    """
    Memeriksa apakah kode peserta sesuai format anonim P01..P999
    (ASCII ketat, diawali 'P', panjang 3-4 karakter, diikuti angka >= 1;
    menolak nama, NIM, atau karakter non-ASCII).
    """
    if not isinstance(code, str):                                                       #baris ini merupakan ketentuan jika tipe "code" bukan string maka:
        return False                                                                    #kembalikan False karena input tidak valid
    cleaned = code.strip().upper()                                                      #hapus spasi dan ubah "code" ke huruf kapital lalu simpan dalam "cleaned"
    if not (                                                                            #baris ini merupakan ketentuan jika panjang tidak 3-4 karakter, bukan ASCII, atau tidak diawali "P" maka:
        3 <= len(cleaned) <= 4
        and cleaned.isascii()
        and cleaned.startswith("P")
    ):
        return False                                                                    #kembalikan False karena format kode peserta tidak sesuai
    digits = cleaned[1:]                                                                #ambil bagian karakter setelah huruf "P" lalu simpan dalam variabel "digits"
    if not digits.isdigit():                                                            #baris ini merupakan ketentuan jika "digits" tidak seluruhnya berupa angka maka:
        return False                                                                    #kembalikan False karena bagian nomor bukan digit murni
    try:                                                                                #coba konversi "digits" ke integer untuk memeriksa batas minimal nomor peserta
        return int(digits) >= 1                                                         #kembalikan True jika nomor peserta >= 1 (otomatis menolak P00 dan P000)
    except ValueError:                                                                  #tangkap "ValueError" jika konversi integer gagal
        return False                                                                    #kembalikan False secara aman tanpa crash


def prompt_participant_code() -> str:                                                   #baris ini membuat fungsi "prompt_participant_code" untuk meminta input kode peserta anonim
    """Meminta dan memvalidasi kode peserta anonim (P01, P02, ...)."""
    while True:                                                                         #baris ini membuat perulangan terus-menerus sampai pengguna mengetik kode anonim yang valid
        raw_code = input("Kode peserta anonim (P01, P02, ...): ")                       #baca input kode peserta dari terminal lalu simpan dalam "raw_code"
        cleaned = raw_code.strip().upper()                                              #hapus spasi dan ubah "raw_code" ke huruf kapital lalu simpan dalam "cleaned"
        if is_valid_participant_code(cleaned):                                          #baris ini merupakan ketentuan jika "cleaned" lolos pemeriksaan "is_valid_participant_code" maka:
            return cleaned                                                              #kembalikan kode peserta anonim yang sudah valid
        print("  [!] Pakai kode anonim seperti P01 atau P02, bukan nama atau NIM.")     #tampilkan pesan penolakan jika pengguna memasukkan nama, NIM, atau format salah


def _safe_int_points(raw_value: object, default: int = 0) -> int:                       #baris ini membuat fungsi "_safe_int_points" untuk mengubah nilai poin ke integer secara aman
    """Mengonversi nilai poin opsi ke integer secara aman tanpa crash."""
    try:                                                                                #coba ubah "raw_value" menjadi bilangan bulat
        parsed = int(raw_value)  # type: ignore[arg-type]                               #konversi "raw_value" ke integer lalu simpan dalam variabel "parsed"
    except (ValueError, TypeError):                                                     #tangkap "ValueError" atau "TypeError" jika nilai poin tidak valid
        return default                                                                  #kembalikan nilai "default" agar program tidak crash
    return parsed if parsed >= 0 else default                                           #kembalikan "parsed" jika tidak negatif, selain itu kembalikan "default"


def collect_answers(                                                                    #baris ini membuat fungsi "collect_answers" untuk menampilkan seluruh skenario dan menghitung akumulasi poin
    questions: list[dict],
) -> tuple[int, dict[str, int], dict[str, int], list[dict]]:
    """
    Menampilkan daftar pertanyaan dari berkas skenario, memvalidasi jawaban A/B/C,
    serta mengakumulasikan poin total, poin per kategori, poin maksimum per kategori,
    dan riwayat jawaban untuk penjelasan alasan feedback.
    """
    initial_categories = list(RECOMMENDATIONS.keys()) or list(DEFAULT_CATEGORIES)       #ambil daftar kategori awal dari kunci "RECOMMENDATIONS" atau cadangan "DEFAULT_CATEGORIES"
    category_points: dict[str, int] = {category: 0 for category in initial_categories}  #buat dictionary "category_points" untuk menampung poin per kategori dengan nilai awal 0
    category_max_points: dict[str, int] = {                                             #buat dictionary "category_max_points" untuk menampung poin maksimal tiap kategori dari 0
        category: 0 for category in initial_categories
    }
    answer_records: list[dict] = []                                                     #buat list kosong "answer_records" untuk menyimpan riwayat detail tiap jawaban pengguna
    total_points = 0                                                                    #inisialisasi variabel "total_points" dengan nilai awal 0
    total_questions = len(questions)                                                    #hitung jumlah seluruh skenario pada "questions" lalu simpan dalam "total_questions"

    for index, item in enumerate(questions, start=1):                                   #baris ini merupakan ketentuan ambil tiap skenario pada "questions" satu per satu mulai nomor 1
        q_id = item.get("id", index)                                                    #ambil id soal dari dictionary "item" (atau pakai "index") lalu simpan dalam "q_id"
        category = item.get("category", "Lainnya")                                      #ambil nama kategori dari "item" (default "Lainnya") lalu simpan dalam "category"
        question_text = item.get("question", "")                                        #ambil teks pertanyaan dari "item" lalu simpan dalam "question_text"
        raw_options = item.get("options", {})                                           #ambil dictionary pilihan jawaban dari "item" lalu simpan dalam "raw_options"

        if category not in category_points:                                             #baris ini merupakan ketentuan jika "category" belum terdaftar di "category_points" maka:
            category_points[category] = 0                                               #daftarkan kategori baru tersebut di "category_points" dengan nilai awal 0
            category_max_points[category] = 0                                           #daftarkan kategori baru tersebut di "category_max_points" dengan nilai awal 0

        options_map: dict[str, dict] = {                                                #normalisasi seluruh huruf kunci opsi (A/B/C) ke huruf kapital lalu simpan dalam "options_map"
            str(key).strip().upper(): value for key, value in raw_options.items()
        }
        valid_keys = tuple(options_map.keys())                                          #ambil daftar kunci opsi yang sah sebagai tuple lalu simpan dalam "valid_keys"
        question_max = max(                                                             #cari nilai poin tertinggi dari semua opsi soal ini lalu simpan dalam "question_max"
            (_safe_int_points(opt.get("points", 0)) for opt in options_map.values()),
            default=2,
        )

        print(f"\n[Skenario Q{q_id} - {index}/{total_questions}] Kategori: {category}") #tampilkan nomor skenario, urutan soal, dan nama kategorinya
        print(f"{question_text}")                                                       #tampilkan teks pertanyaan skenario
        for key in valid_keys:                                                          #baris ini merupakan ketentuan ambil setiap huruf opsi pada "valid_keys" satu per satu
            option_text = options_map[key].get("text", "")                              #ambil teks deskripsi pilihan jawaban lalu simpan dalam "option_text"
            print(f"  {key}. {option_text}")                                            #tampilkan huruf pilihan beserta teks jawabannya

        selected_key = prompt_valid_choice(                                             #panggil "prompt_valid_choice" untuk meminta jawaban valid pengguna lalu simpan dalam "selected_key"
            valid_keys,
            f"Pilihan jawaban Anda ({'/'.join(valid_keys)}): ",
        )
        points = _safe_int_points(options_map[selected_key].get("points", 0))           #ambil nilai poin dari pilihan "selected_key" secara aman lalu simpan dalam "points"
        total_points += points                                                          #tambahkan "points" ke akumulasi "total_points"
        category_points[category] += points                                             #tambahkan "points" ke akumulasi poin kategori terkait
        category_max_points[category] += question_max                                   #tambahkan "question_max" ke poin maksimal kategori terkait
        answer_records.append(                                                          #simpan ringkasan jawaban soal ini sebagai dictionary ke dalam list "answer_records"
            {
                "id": q_id,
                "category": category,
                "choice": selected_key,
                "points": points,
                "max_points": question_max,
                "option_text": options_map[selected_key].get("text", ""),
            }
        )

    active_points = {                                                                   #saring "category_points" agar hanya menyisakan kategori yang benar-benar punya soal di CSV
        cat: pts
        for cat, pts in category_points.items()
        if category_max_points.get(cat, 0) > 0
    }
    active_max = {                                                                      #saring "category_max_points" agar hanya menyisakan kategori aktif dengan poin maksimal > 0
        cat: m_pts for cat, m_pts in category_max_points.items() if m_pts > 0
    }
    return total_points, active_points, active_max, answer_records                      #kembalikan total poin, poin aktif per kategori, poin maksimal aktif, dan riwayat jawaban


def _build_weakness_reasons(                                                            #baris ini membuat fungsi "_build_weakness_reasons" untuk menyusun teks alasan kelemahan per kategori
    category: str,
    answer_records: list[dict],
) -> str:
    """Merangkum jawaban skenario yang membuat suatu kategori memperoleh skor rendah."""
    category_answers = [                                                                #saring riwayat jawaban pada "answer_records" khusus untuk kategori yang diminta
        rec for rec in answer_records if rec.get("category") == category
    ]
    weak_items = [                                                                      #ambil hanya jawaban yang poinnya lebih kecil dari poin maksimal soal tersebut
        rec for rec in category_answers if rec["points"] < rec["max_points"]
    ]

    if not weak_items:                                                                  #baris ini merupakan ketentuan jika tidak ada jawaban lemah pada kategori ini maka:
        return "Seluruh skenario pada kategori ini sudah dijawab dengan kebiasaan aman." #kembalikan pesan bahwa seluruh skenario kategori ini sudah aman

    parts = []                                                                          #buat list kosong "parts" untuk menampung potongan teks alasan tiap soal
    for rec in weak_items:                                                              #baris ini merupakan ketentuan ambil setiap jawaban lemah pada "weak_items" satu per satu
        quality = OPTION_QUALITY_LABELS.get(rec["points"], f"{rec['points']} poin")     #ambil label keterangan poin dari "OPTION_QUALITY_LABELS" lalu simpan dalam "quality"
        parts.append(f"Q{rec['id']} dijawab {rec['choice']} ({quality})")               #tambahkan format "Q<id> dijawab <huruf> (<kualitas>)" ke list "parts"
    return "; ".join(parts)                                                             #gabungkan seluruh isi "parts" dengan pemisah "; " lalu kembalikan hasilnya


def build_report_content(                                                               #baris ini membuat fungsi "build_report_content" untuk merakit teks feedback 3-bagian (Hasil, Alasan, Saran)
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
    timestamp_str = generated_at or datetime.now().strftime("%Y-%m-%d %H:%M:%S")        #pakai "generated_at" jika tersedia, atau ambil waktu sekarang lalu simpan dalam "timestamp_str"
    records = answer_records or []                                                      #pakai "answer_records" jika ada, atau list kosong agar aman saat diproses
    lines = [                                                                           #baris ini membuat list "lines" berisi baris-baris header laporan dan bagian 1 (Hasil Penilaian)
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

    for category, cat_score in category_scores.items():                                 #baris ini merupakan ketentuan ambil setiap pasangan kategori dan skornya dari "category_scores"
        raw_pts = category_points.get(category, 0)                                      #ambil poin mentah kategori dari "category_points" lalu simpan dalam "raw_pts"
        max_cat_pts = category_max_points.get(category, 4)                              #ambil poin maksimal kategori dari "category_max_points" lalu simpan dalam "max_cat_pts"
        lines.append(                                                                   #tambahkan baris rincian persentase dan poin kategori ke list "lines"
            f"  - {category:<34}: {format_score(cat_score):>3}%  "
            f"(Poin: {raw_pts}/{max_cat_pts})"
        )

    lines.append(LINE_SINGLE)                                                           #tambahkan garis pembatas sebelum bagian alasan dan saran
    lines.append("[2. ALASAN & 3. SARAN TINDAKAN AMAN PRIORITAS]")                      #tambahkan judul bagian 2 (Alasan) dan 3 (Saran)

    if lowest_categories:                                                               #baris ini merupakan ketentuan jika daftar "lowest_categories" tidak kosong maka:
        min_score_val = min(category_scores[cat] for cat in lowest_categories)          #cari nilai skor minimum di antara "lowest_categories" lalu simpan dalam "min_score_val"
        if min_score_val >= 100:                                                        #baris ini merupakan ketentuan jika skor minimum sudah 100% (sempurna) maka:
            lines.append(                                                               #tambahkan pesan apresiasi skor maksimal ke list "lines"
                "  Seluruh kategori telah mencapai skor maksimal (100%)!"
            )
            lines.append(                                                               #tambahkan ajakan mempertahankan kebiasaan aman ke list "lines"
                "  Pertahankan kebiasaan aman Anda pada seluruh aspek berikut:"
            )
        elif len(lowest_categories) > 1:                                                #baris ini merupakan ketentuan jika ada lebih dari satu kategori terlemah yang seri (tie) maka:
            lines.append(                                                               #tambahkan keterangan jumlah kategori yang skor terendahnya seri
                f"  Terdeteksi {len(lowest_categories)} area terlemah dengan skor "
                f"terendah seri ({format_score(min_score_val)}%):"
            )
        else:                                                                           #jika hanya ada satu kategori terlemah utama maka:
            lines.append(                                                               #tambahkan nama kategori terlemah prioritas utama beserta skornya
                f"  Area terlemah prioritas utama "
                f"({lowest_categories[0]} - {format_score(min_score_val)}%):"
            )

        for category in lowest_categories:                                              #baris ini merupakan ketentuan ambil setiap kategori pada "lowest_categories" satu per satu
            reason_text = _build_weakness_reasons(category, records)                    #panggil "_build_weakness_reasons" untuk menyusun alasan kelemahan kategori ini
            advice = recommendations.get(category, "").strip()                          #ambil teks saran rekomendasi untuk kategori ini lalu hapus spasi tepinya
            if not advice:                                                              #baris ini merupakan ketentuan jika saran rekomendasi untuk kategori ini kosong maka:
                advice = (                                                              #isi variabel "advice" dengan saran keamanan umum cadangan
                    "Tingkatkan kebiasaan keamanan pada aspek ini secara konsisten."
                )
            lines.append(f"  * [{category} - {format_score(category_scores[category])}%]")  #tambahkan baris nama kategori prioritas beserta persentase skornya
            lines.append(f"    Alasan : {reason_text}")                                 #tambahkan baris penjelasan alasan kelemahan kategori
            lines.append(f"    Saran  : {advice}")                                      #tambahkan baris saran tindakan aman untuk kategori
    else:                                                                               #jika tidak ada kategori pada "lowest_categories" maka:
        lines.append("  Tidak ada rekomendasi khusus yang perlu ditampilkan.")          #tambahkan keterangan bahwa tidak ada rekomendasi khusus

    lines.append(LINE_DOUBLE)                                                           #tambahkan garis pembatas ganda sebagai penutup laporan
    return "\n".join(lines)                                                             #gabungkan seluruh elemen list "lines" dipisah baris baru lalu kembalikan hasilnya


def prompt_save_confirmation() -> bool:                                                 #baris ini membuat fungsi "prompt_save_confirmation" untuk menanyakan konfirmasi simpan file TXT
    """Meminta konfirmasi penyimpanan laporan TXT lengkap (Y/N) dari pengguna."""
    choice = prompt_valid_choice(                                                       #panggil "prompt_valid_choice" dengan opsi ("Y", "N") lalu simpan jawabannya dalam "choice"
        ("Y", "N"),
        "\nSimpan laporan lengkap (.txt, chmod 600) ke folder 'reports/'? (Y/N): ",
    )
    return choice == "Y"                                                                #kembalikan True jika pengguna memilih "Y", atau False jika memilih "N"


def run_assessment_session(scenario_path: Path = DEFAULT_SCENARIO_CSV) -> int:          #baris ini membuat fungsi "run_assessment_session" untuk menjalankan satu sesi evaluasi penuh
    """Menjalankan satu sesi evaluasi utuh mulai dari baca berkas CSV hingga catat log."""
    try:                                                                                #coba muat daftar skenario dari berkas CSV eksternal secara aman
        questions = load_scenarios_from_csv(scenario_path)                              #panggil "load_scenarios_from_csv" lalu simpan daftar soal dalam variabel "questions"
    except (OSError, ValueError, TypeError) as err:                                     #tangkap error baca file atau data rusak agar program tidak crash
        print(                                                                          #tampilkan pesan error pembacaan berkas skenario ke terminal
            f"\n[ERROR] Gagal membaca berkas skenario '{scenario_path.name}': {err}"
        )
        return 1                                                                        #kembalikan kode 1 sebagai tanda sesi evaluasi gagal dimuat

    if not questions:                                                                   #baris ini merupakan ketentuan jika list "questions" kosong maka:
        print(                                                                          #tampilkan pesan bahwa tidak ada skenario yang berhasil dimuat
            f"\n[ERROR] Tidak ada skenario yang dapat dimuat dari '{scenario_path.name}'."
        )
        return 1                                                                        #kembalikan kode 1 dan hentikan sesi dengan aman

    print(                                                                              #tampilkan informasi jumlah skenario yang berhasil dimuat dari berkas CSV
        f"\n[INFO] Berhasil memuat {len(questions)} skenario dari berkas "
        f"'{scenario_path.name}'."
    )
    participant_code = prompt_participant_code()                                        #minta kode peserta anonim yang valid lalu simpan dalam "participant_code"
    total_points, category_points, category_max_points, answer_records = (              #jalankan "collect_answers" untuk mengumpulkan seluruh poin dan riwayat jawaban pengguna
        collect_answers(questions)
    )

    max_total_points = sum(category_max_points.values())                                #jumlahkan seluruh poin maksimal kategori lalu simpan dalam "max_total_points"
    if max_total_points <= 0:                                                           #baris ini merupakan ketentuan jika "max_total_points" bernilai <= 0 (mencegah ZeroDivisionError) maka:
        print(                                                                          #tampilkan pesan error bahwa total poin maksimum skenario tidak valid
            "\n[ERROR] Total poin maksimum skenario tidak valid (0). "
            "Periksa kolom poin pada berkas skenario CSV."
        )
        return 1                                                                        #kembalikan kode 1 agar perhitungan tidak membagi dengan nol

    category_scores = calculate_category_scores(category_points)                        #hitung skor masing-masing kategori lewat fungsi "calculate_category_scores"
    for cat, max_pts in category_max_points.items():                                    #baris ini merupakan ketentuan periksa setiap kategori dan poin maksimalnya
        if max_pts > 0 and max_pts != 4:                                                #jika poin maksimal kategori berbeda dari standar 4 maka:
            category_scores[cat] = round((category_points[cat] / max_pts) * 100, 2)     #hitung ulang persentase kategori secara proporsional terhadap "max_pts"
    final_score = (                                                                     #hitung skor akhir lewat "calculate_final_score" jika maks 20, atau hitung proporsional jika berbeda
        calculate_final_score(total_points)
        if max_total_points == 20
        else round((total_points / max_total_points) * 100, 2)
    )
    classification = classify_score(final_score)                                        #tentukan label klasifikasi skor lewat fungsi "classify_score"
    lowest_categories = get_lowest_categories(category_scores)                          #cari daftar kategori dengan skor terendah lewat fungsi "get_lowest_categories"

    report_content = build_report_content(                                              #susun teks lengkap feedback 3-bagian lalu simpan dalam variabel "report_content"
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

    print()                                                                             #tampilkan satu baris kosong sebelum ringkasan hasil
    print(report_content)                                                               #tampilkan seluruh isi "report_content" ke terminal

    try:                                                                                #coba catat hasil evaluasi ke berkas log anonim CSV
        csv_log_path = append_anonymous_log(                                            #panggil "append_anonymous_log" lalu simpan alamat file log dalam "csv_log_path"
            participant_code=participant_code,
            final_score=final_score,
            classification=classification,
            lowest_categories=lowest_categories,
        )
        print(f"\n[LOG ANONIM] Hasil {participant_code} tercatat ke: {csv_log_path}")   #tampilkan konfirmasi bahwa log anonim berhasil dicatat
    except OSError as err:                                                              #tangkap "OSError" jika gagal menulis ke file log CSV
        print(f"\n[ERROR] Gagal mencatat log anonim CSV: {err}")                        #tampilkan pesan error penulisan log tanpa menghentikan program

    if prompt_save_confirmation():                                                      #baris ini merupakan ketentuan jika pengguna setuju menyimpan laporan TXT (Y) maka:
        try:                                                                            #coba simpan file laporan TXT dengan izin chmod 600
            saved_path = save_assessment_report(report_content)                         #panggil "save_assessment_report" lalu simpan alamat file dalam "saved_path"
            print(f"[BERHASIL] Laporan TXT tersimpan di: {saved_path} (chmod 600)")     #tampilkan konfirmasi alamat file laporan yang tersimpan
        except OSError as err:                                                          #tangkap "OSError" jika penyimpanan file laporan TXT gagal
            print(f"\n[ERROR] Gagal menyimpan berkas laporan TXT: {err}")               #tampilkan pesan error penyimpanan file TXT
            return 1                                                                    #kembalikan kode 1 sebagai tanda penyimpanan laporan gagal
    else:                                                                               #jika pengguna memilih tidak menyimpan laporan TXT (N) maka:
        print("[INFO] Laporan TXT tambahan dilewati (rekap CSV anonim tetap tercatat).") #tampilkan info bahwa laporan TXT dilewati namun log CSV tetap tercatat

    return 0                                                                            #kembalikan kode 0 sebagai tanda sesi evaluasi selesai normal


def main() -> int:                                                                      #baris ini membuat fungsi "main" sebagai pengendali menu utama aplikasi
    """Fungsi utama pengendali menu perulangan while True Cyber Hygiene Scorecard."""
    display_banner()                                                                    #panggil "display_banner" untuk menampilkan judul dan pesan privasi di awal program

    while True:                                                                         #baris ini membuat perulangan menu utama terus berjalan sampai pengguna memilih keluar
        print("\n== Menu Cyber Hygiene Scorecard ==")                                   #tampilkan judul menu utama
        try:                                                                            #coba minta pilihan menu angka (1 atau 0) dengan penanganan Ctrl+C / EOF
            menu_choice = prompt_valid_menu_number(                                     #panggil "prompt_valid_menu_number" lalu simpan pilihan angka dalam "menu_choice"
                (1, 0),
                "1) Mulai Evaluasi   0) Keluar   Pilih (1/0): ",
            )
        except (KeyboardInterrupt, EOFError):                                           #tangkap "KeyboardInterrupt" atau "EOFError" jika pengguna menutup terminal paksa
            print("\n\n[INFO] Program ditutup oleh pengguna. Sampai jumpa!")            #tampilkan pesan penutupan program secara sopan
            return 130                                                                  #kembalikan kode keluar 130 (standar interupsi pengguna di terminal)

        if menu_choice == 0:                                                            #baris ini merupakan ketentuan jika pengguna memilih angka 0 (Keluar) maka:
            print("[INFO] Terima kasih telah menggunakan Cyber Hygiene Scorecard!")     #tampilkan pesan terima kasih
            return 0                                                                    #kembalikan kode 0 dan akhiri program

        try:                                                                            #coba jalankan satu sesi evaluasi penuh
            run_assessment_session()                                                    #panggil fungsi "run_assessment_session" untuk memulai pertanyaan skenario
        except (KeyboardInterrupt, EOFError):                                           #tangkap interupsi saat sesi berlangsung agar pengguna kembali ke menu utama
            print("\n\n[INFO] Sesi evaluasi dibatalkan. Kembali ke menu utama.")        #tampilkan info bahwa sesi dibatalkan lalu lanjut ke iterasi menu berikutnya

    return 0                                                                            #kembalikan kode keluar 0 sebagai penutup fungsi main


if __name__ == "__main__":                                                              #baris ini merupakan ketentuan jika file ini dijalankan langsung dari terminal maka:
    sys.exit(main())                                                                    #jalankan fungsi "main" lalu teruskan kode keluarnya ke sistem melalui "sys.exit"
