import csv
from collections import counter
from pathlib import Path
from statistics import mean

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_LOG = ROOT_DIR / "reports" / "hasil_uji.csv"

def analyze_results(csv_path=DEFAULT_LOG):
    """Menganalisis jumlah peserta, rata-rata skor, dan area terlemah."""

    valid_scores = []
    weakest_counter = counter()

    try:
        with open(csv_path, "r", encoding="utf-8", newline="") as file:
            reader = csv.reader(file)

            for row in reader:
                # Format: peserta, skor_akhir, kategori, area_terlemah
                if len(row) !=4:
                    continue

                participant, raw_score, clqssification, weakest = row

                try:
                    score = float(raw_score)
                except ValueError:
                    #Lewati header atau skor yg bukan angka
                    continue

                if not participant.strip():
                    continue

                if not 0 <= score <= 100:
                    continue

                valid_scores.append(score)

                if weakest.strip() and weakest.strip() != "-":
                    for category in weakest.split(","):
                        category = category.strip()
                        if category:
                            weakest_counter[category] += 1

    except FileNotFoundError:
        print(f"[ERROR] File tidak ditemukan: {csv_path}")
        return None

    except OSError as error:
        print(f"[ERROR] File gagal dibaca: {error}")
        return None

    if not valid_scores:
        print("[INFO] Tidak ada data hasil uji yang valid.")
        return {
            "participants": 0,
            "average_score": 0,
            "weakest_areas": [],
        }

    result = {
        "participant_count": len(valid_scores),
        "average_score": round(mean(valid_scores), 2),
        "weakest_areas": weakest_counter.most_common(),
    }

    print("\n=== ANALISIS USER TESTING ===")
    print(f"Jumlah peserta : {result['participant_count']}")
    print(f"Rata-rata skor : {result['average_score']} / 100")

    if result["weakest_areas"]:
        print("\nArea terlemah paling sering muncul:")
        for category, count in result["weakest_areas"]:
            print(f"- {category}: {count} kali")
    else:
        print("\nBelum ada data area terlemah.")

    return result

if __name__ == "__main__":
    analyze_results()