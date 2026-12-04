"""Test untuk scoring.py - Cyber Hygiene Scorecard."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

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