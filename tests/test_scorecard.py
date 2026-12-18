"""Test untuk scoring.py - Cyber Hygiene Scorecard."""
import sys
import os

ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'src'))

import builtins
import contextlib
import io
import tempfile
from pathlib import Path

from src.main import is_valid_participant_code, prompt_valid_choice, run_assessment_session
from src.questions_data import load_scenarios_from_csv
from scoring import (
    calculate_category_scores,
    calculate_final_score,
    classify_score,
    get_lowest_categories,
)

def test_category_scores_normal():
    result = calculate_category_scores({"Password": 4, "Update": 2})
    assert result == {"Password": 100.0, "Update": 50.0}

def test_category_scores_nol():
    result = calculate_category_scores({"Password": 0})
    assert result == {"Password": 0.0}

def test_final_score_penuh():
    assert calculate_final_score(20) == 100.0

def test_final_score_setengah():
    assert calculate_final_score(10) == 50.0

def test_final_score_nol():
    assert calculate_final_score(0) == 0.0

def test_classify_baik():
    assert classify_score(80) == "Baik"
    assert classify_score(100) == "Baik"

def test_classify_cukup():
    assert classify_score(60) == "Cukup"
    assert classify_score(79) == "Cukup"

def test_classify_perlu_ditingkatkan():
    assert classify_score(0) == "Perlu Ditingkatkan"
    assert classify_score(59) == "Perlu Ditingkatkan"

def test_lowest_satu_kategori():
    scores = {"A": 100.0, "B": 50.0, "C": 75.0}
    assert get_lowest_categories(scores) == ["B"]

def test_lowest_seri():
    scores = {"A": 50.0, "B": 50.0, "C": 75.0}
    assert sorted(get_lowest_categories(scores)) == ["A", "B"]


# --- Kasus batas: kode peserta ---
def test_kode_peserta_batas():
    assert is_valid_participant_code("P01")
    assert not is_valid_participant_code("P00")


# --- Kasus aneh: file, CSV, dan input ---
def _muat_csv(isi):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "uji.csv"
        path.write_text(isi, encoding="utf-8")
        return load_scenarios_from_csv(path, silent=True)

def test_file_skenario_hilang():
    assert load_scenarios_from_csv("tidak_ada.csv", silent=True) == []

def test_csv_rusak_poin_bukan_angka():
    # TEMUAN: poin bukan angka belum ditangani, program berhenti dengan ValueError.
    try:
        _muat_csv("id,category,question,opt_a_points\n1,Password Security,Tes,abc\n")
    except ValueError:
        return
    assert False, "seharusnya muncul ValueError"

def test_file_kosong():
    assert _muat_csv("") == []

def test_analisis_file_kosong_dibatalkan():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "kosong.csv"
        path.write_text("", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            assert run_assessment_session(path) == 1

def test_input_salah_diminta_ulang():
    jawaban = iter(["5", "", "xyz", "a"])
    asli = builtins.input
    builtins.input = lambda _prompt="": next(jawaban)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            assert prompt_valid_choice(("A", "B", "C"), "") == "A"
    finally:
        builtins.input = asli


if __name__ == "__main__":
    tests = [f for n, f in list(globals().items()) if n.startswith("test_")]
    for test in tests:
        test()
        print("LULUS", test.__name__)
    print(f"{len(tests)} tes lulus")