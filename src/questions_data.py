"""
Modul Bank Pertanyaan & Rekomendasi Keamanan
Penanggung Jawab: Firembulan Nurhaniza (Security Research & Assessment)

Aturan sesuai Proposal Mini PBL:
- Total 10 pertanyaan yang terbagi rata dalam 5 kategori (masing-masing 2 pertanyaan):
  1. Password Security
  2. Multi-Factor Authentication (MFA)
  3. Software Update
  4. Data Backup
  5. Message Security
- Setiap pertanyaan memiliki 3 pilihan kebiasaan dengan bobot poin:
  - Aman          = 2 poin
  - Kadang-kadang = 1 poin
  - Kurang aman   = 0 poin
- Tidak boleh meminta password asli, OTP, token, atau identitas sensitif.
"""

# TODO (Firembulan): Isi daftar 10 pertanyaan & pilihan jawaban di struktur berikut

QUESTIONS = [
    {
        "id": 1,
        "category": "Password Security",
        "question": "Bagaimana kamu membuat sandi akun kampus baru?",
        "options": {
            "A": {"text": "Pakai sandi panjang dan unik untuk akun itu.", "points": 2},
            "B": {"text": "Buat variasi dari sandi akun lain.", "points": 1},
            "C": {"text": "Pakai ulang sandi yang sama atau pola nama sendiri.", "points": 0},
        },
    },
    {
        "id": 2,
        "category": "Password Security",
        "question": "Bagaimana kamu menyimpan sandi yang sulit diingat?",
        "options": {
            "A": {"text": "Gunakan pengelola sandi terkunci atau simpan catatan di tempat terkunci.", "points": 2},
            "B": {"text": "Lindungi sebagian catatan, sisanya masih mudah diakses.", "points": 1},
            "C": {"text": "Simpan di catatan terbuka atau tempel di tempat yang terlihat.", "points": 0},
        },
    },
    {
        "id": 3,
        "category": "Multi-Factor Authentication (MFA)",
        "question": "Di mana kamu mengaktifkan verifikasi tambahan?",
        "options": {
            "A": {"text": "Pada semua akun penting yang mendukungnya.", "points": 2},
            "B": {"text": "Hanya pada sebagian akun penting.", "points": 1},
            "C": {"text": "Belum mengaktifkannya pada akun yang mendukungnya.", "points": 0},
        },
    },
    {
        "id": 4,
        "category": "Multi-Factor Authentication (MFA)",
        "question": "Ada permintaan persetujuan masuk yang tidak kamu mulai. Apa tindakanmu?",
        "options": {
            "A": {"text": "Tolak dan periksa aktivitas akun dari aplikasi resmi.", "points": 2},
            "B": {"text": "Abaikan tanpa memeriksa aktivitas akun.", "points": 1},
            "C": {"text": "Setujui agar notifikasi berhenti.", "points": 0},
        },
    },
    {
        "id": 5,
        "category": "Software Update",
        "question": "Ada pembaruan keamanan resmi. Kapan kamu memasangnya?",
        "options": {
            "A": {"text": "Segera, atau pada jadwal terdekat yang sudah ditentukan.", "points": 2},
            "B": {"text": "Tunda sampai ada pengingat berikutnya.", "points": 1},
            "C": {"text": "Lewati tanpa rencana memperbarui.", "points": 0},
        },
    },
    {
        "id": 6,
        "category": "Software Update",
        "question": "Bagaimana aplikasi yang jarang dipakai tetap diperbarui?",
        "options": {
            "A": {"text": "Aktifkan pembaruan otomatis atau periksa rutin di sumber resmi.", "points": 2},
            "B": {"text": "Periksa sesekali saat hendak memakainya.", "points": 1},
            "C": {"text": "Biarkan tanpa pemeriksaan atau pembaruan.", "points": 0},
        },
    },
    {
        "id": 7,
        "category": "Data Backup",
        "question": "Di mana kamu menyimpan salinan tugas?",
        "options": {
            "A": {"text": "Simpan salinan di cloud atau media terpisah dari perangkat utama.", "points": 2},
            "B": {"text": "Buat duplikat di perangkat yang sama.", "points": 1},
            "C": {"text": "Simpan satu file saja.", "points": 0},
        },
    },
    {
        "id": 8,
        "category": "Data Backup",
        "question": "Jika laptop bermasalah, bagaimana kamu memulihkan tugas?",
        "options": {
            "A": {"text": "Sudah mencoba mengambil dan membuka salinan dari lokasi lain.", "points": 2},
            "B": {"text": "Tahu lokasi cadangan, tetapi belum menguji pemulihan.", "points": 1},
            "C": {"text": "Belum tahu cara mengambil salinan atau akan mengerjakan ulang tugas.", "points": 0},
        },
    },
    {
        "id": 9,
        "category": "Message Security",
        "question": "Apa yang kamu periksa sebelum membuka tautan grup kelas?",
        "options": {
            "A": {"text": "Periksa alamat tujuan dan konfirmasi jika pesan meragukan.", "points": 2},
            "B": {"text": "Hanya lihat identitas pengirim atau topik pesan.", "points": 1},
            "C": {"text": "Langsung buka tautannya.", "points": 0},
        },
    },
    {
        "id": 10,
        "category": "Message Security",
        "question": "Ada lampiran tugas yang tak kamu tunggu. Apa tindakanmu?",
        "options": {
            "A": {"text": "Periksa jenis file dan konfirmasi ke pengirim lewat jalur lain sebelum membuka.", "points": 2},
            "B": {"text": "Periksa nama atau ekstensi file saja.", "points": 1},
            "C": {"text": "Langsung buka lampirannya.", "points": 0},
        },
    },
]

# TODO (Firembulan): Isi teks rekomendasi tindakan aman untuk masing-masing kategori
RECOMMENDATIONS = {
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
