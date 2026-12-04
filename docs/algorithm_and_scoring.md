# 📐 Desain Algoritma, Flowchart, & Aturan Scoring

> **Penanggung Jawab:** Rizal Oky Alghifari (`4332611027`) — *System & Algorithm Designer*

---

## 1. Flowchart Alur Utama Program
Diagram alur eksekusi **Cyber Hygiene Scorecard** sesuai rancangan proposal:

```mermaid
flowchart TD
    A([Mulai]) --> B[Inisialisasi total_points = 0]
    B --> C[Inisialisasi poin untuk 5 kategori = 0]
    C --> D[Atur nomor pertanyaan = 1]

    D --> E{Nomor pertanyaan <= 10?}
    E -- Ya --> F[Ambil data pertanyaan]
    F --> G[Tampilkan pertanyaan dan pilihan jawaban]
    G --> H[/Input jawaban pengguna/]

    H --> I{Apakah jawaban valid?}
    I -- Tidak --> J[Tampilkan pesan pilihan tidak valid]
    J --> H

    I -- Ya --> K[Ambil poin berdasarkan jawaban]
    K --> L[Ambil kategori dari data pertanyaan]
    L --> M[Tambahkan poin ke total_points]
    M --> N[Tambahkan poin ke kategori terkait]
    N --> O[Nomor pertanyaan = nomor pertanyaan + 1]
    O --> E

    E -- Tidak --> P[Hitung skor setiap kategori]
    P --> Q[Hitung skor akhir]
    Q --> R{Skor akhir >= 80?}

    R -- Ya --> S[Klasifikasi = Baik]
    R -- Tidak --> T{Skor akhir >= 60?}
    T -- Ya --> U[Klasifikasi = Cukup]
    T -- Tidak --> V[Klasifikasi = Perlu Ditingkatkan]

    S --> W[Cari skor kategori terendah]
    U --> W
    V --> W

    W --> X[Bandingkan skor seluruh kategori]
    X --> Y{Apakah ada lebih dari satu kategori dengan skor terendah?}

    Y -- Ya --> Z[Ambil semua kategori dengan skor terendah]
    Y -- Tidak --> AA[Ambil satu kategori dengan skor terendah]

    Z --> AB[Ambil rekomendasi untuk kategori prioritas]
    AA --> AB

    AB --> AC[Tampilkan total poin dan skor akhir]
    AC --> AD[Tampilkan klasifikasi dan skor kategori]
    AD --> AE[Tampilkan rekomendasi prioritas]

    AE --> AF{Pengguna memilih simpan laporan?}
    AF -- Ya --> AG[Generate dan simpan laporan TXT]
    AG --> AH[Atur permission file menjadi 600]
    AH --> AI([Selesai])

    AF -- Tidak --> AI
```

*(Silakan diperluas dengan detail perulangan 1–10 pertanyaan pada tahap desain).*

---

## 2. Pseudocode Program
```text
BEGIN CyberHygieneScorecard

    INITIALIZE:
        total_points = 0

        category_points = {
            "Password Security": 0,
            "Multi-Factor Authentication (MFA)": 0,
            "Software Update": 0,
            "Data Backup": 0,
            "Message Security": 0
        }

        max_questions = 10
        question_number = 1

    DISPLAY "CYBER HYGIENE SCORECARD"

    WHILE question_number <= max_questions:

        question = QUESTIONS[question_number]

        DISPLAY question["question"]
        DISPLAY available answer options

        REPEAT:
            INPUT user_answer

            IF user_answer is not a valid option:
                DISPLAY "Pilihan tidak valid. Silakan ulangi."
            END IF

        UNTIL user_answer is a valid option

        points = GET_POINTS(question, user_answer)

        category = question["category"]

        total_points = total_points + points

        category_points[category] =
            category_points[category] + points

        question_number = question_number + 1

    END WHILE


    // CALCULATE SCORES

    FOR each category IN category_points:

        category_scores[category] =
            (category_points[category] / 4) * 100

    END FOR

    final_score = (total_points / 20) * 100


    // DETERMINE CLASSIFICATION

    IF final_score >= 80:
        classification = "Baik"

    ELSE IF final_score >= 60:
        classification = "Cukup"

    ELSE:
        classification = "Perlu Ditingkatkan"

    END IF


    // FIND LOWEST-SCORING CATEGORY

    lowest_score = MINIMUM value in category_scores

    lowest_categories = EMPTY LIST

    FOR each category IN category_scores:

        IF category_scores[category] == lowest_score:
            ADD category TO lowest_categories
        END IF

    END FOR


    // DETERMINE PRIORITY RECOMMENDATIONS

    IF number of lowest_categories > 1:

        DISPLAY "Terdapat beberapa kategori dengan skor terendah"

    ELSE:

        DISPLAY "Terdapat satu kategori dengan skor terendah"

    END IF

    recommendations =
        GET_RECOMMENDATIONS(lowest_categories)


    // DISPLAY ASSESSMENT RESULTS

    DISPLAY "CYBER HYGIENE REPORT"
    DISPLAY total_points
    DISPLAY final_score
    DISPLAY classification
    DISPLAY category_scores
    DISPLAY lowest_categories
    DISPLAY recommendations


    // OPTIONAL REPORT GENERATION

    ASK "Apakah Anda ingin menyimpan laporan? (Ya/Tidak)"
    INPUT save_choice

    IF save_choice == "Ya":

        GENERATE TXT REPORT
        SAVE REPORT
        SET FILE PERMISSION TO 600

    END IF

    DISPLAY "Assessment completed"

END CyberHygieneScorecard
```

---

## 3. Spesifikasi Rumus Perhitungan
* **Poin per Jawaban:** Aman = `2`, Kadang-kadang = `1`, Kurang aman = `0`
* **Poin Maksimum per Kategori (2 pertanyaan):** `4` poin
* **Poin Maksimum Total (10 pertanyaan):** `20` poin
* **Skor Kategori:** `(Poin Kategori / 4) * 100`
* **Skor Akhir:** `(Total Poin / 20) * 100`
* **Klasifikasi:**
  * `80 - 100` -> **Baik**
  * `60 - 79`  -> **Cukup**
  * `0 - 59`   -> **Perlu Ditingkatkan**
* **Penanganan Skor Terendah Seri (*Tie*):** Jika lebih dari satu kategori memiliki nilai minimum yang sama, tampilkan rekomendasi untuk seluruh kategori terendah tersebut.
