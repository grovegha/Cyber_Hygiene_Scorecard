# 🧪 Dokumentasi Pengujian Teknis & Feedback Pengguna

> **Penanggung Jawab:** Wahyu Iqbal Apriliansyah (`4332611019`) — *Testing & Documentation*

---

## 1. Hasil Pengujian 6 Skenario Teknis

| No. | Skenario Uji | Input Uji | Hasil yang Diharapkan | Hasil Aktual | Status |
| :-: | :--- | :--- | :--- | :--- | :---: |
| 1 | Nilai maksimum | Semua jawaban bernilai `2` | Skor akhir `100` (Kategori: **Baik**) | *Belum diuji* | ⏳ |
| 2 | Nilai minimum | Semua jawaban bernilai `0` | Skor akhir `0` (Kategori: **Perlu Ditingkatkan**) | *Belum diuji* | ⏳ |
| 3 | Nilai kombinasi | Kombinasi jawaban `2`, `1`, `0` | Skor per kategori & skor total akurat sesuai rumus | *Belum diuji* | ⏳ |
| 4 | Validasi input salah | Karakter/angka di luar opsi valid | Input ditolak & diminta ulang tanpa error/crash | *Belum diuji* | ⏳ |
| 5 | Akurasi rekomendasi | 1 kategori terendah & kasus seri (*tie*) | Menampilkan kategori skor terendah (semua yang seri tampil) | *Belum diuji* | ⏳ |
| 6 | Laporan & izin Linux | Simpan laporan di Linux | File `.txt` terbuat, terbaca (`cat`), & permission `-rw-------` (`600`) | *Belum diuji* | ⏳ |

---

## 2. Rekapitulasi User Testing (Minimal 10 Pengguna Eksternal)
> *Catatan Privasi: Seluruh responden luar kelompok dicatat secara anonim (Responden 1 s/d Responden 10+).*

| Kode Responden | Kemudahan Navigasi (1-5) | Kejelasan Pertanyaan (1-5) | Pemahaman Skor (1-5) | Manfaat Rekomendasi (1-5) | Masukan Singkat |
| :---: | :---: | :---: | :---: | :---: | :--- |
| R-01 | - | - | - | - | *...* |
| R-02 | - | - | - | - | *...* |
| R-03 | - | - | - | - | *...* |
| R-04 | - | - | - | - | *...* |
| R-05 | - | - | - | - | *...* |
| R-06 | - | - | - | - | *...* |
| R-07 | - | - | - | - | *...* |
| R-08 | - | - | - | - | *...* |
| R-09 | - | - | - | - | *...* |
| R-10 | - | - | - | - | *...* |

---

## 3. Evaluasi & Rencana Perbaikan

### Temuan pengujian teknis
* Unit test: 16 tes lulus.
* Jika kolom poin di `skenario.csv` bukan angka, program berhenti dengan `ValueError`.
  Rencana perbaikan: tangani `ValueError` di `load_scenarios_from_csv` dan tampilkan pesan error.

### Temuan dari responden
* *(Diisi setelah user testing).*