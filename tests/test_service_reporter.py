"""Unit tests for Community Service Performance Reporter data pipeline."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import numpy as np
from sample_data import generate_kpi_data, generate_incidents, generate_outcomes, generate_programmes


def test_programmes_populated():
    programmes = generate_programmes()
    assert len(programmes) >= 6
    assert "Mental Health Support" in programmes


def test_kpi_shape():
    df = generate_kpi_data(months=6)
    programmes = generate_programmes()
    assert len(df) == len(programmes) * 6
    assert "positive_outcomes_pct" in df.columns
    assert "client_satisfaction_pct" in df.columns


def test_kpi_value_ranges():
    df = generate_kpi_data()
    assert df["positive_outcomes_pct"].between(0, 100).all()
    assert df["client_satisfaction_pct"].between(0, 100).all()
    assert (df["new_referrals"] > 0).all()
    assert (df["avg_wait_days"] > 0).all()


def test_incidents_shape():
    df = generate_incidents(n_incidents=50)
    assert len(df) == 50
    assert "category" in df.columns
    assert "severity" in df.columns


def test_incident_severity_values():
    df = generate_incidents()
    valid_severities = {"Low", "Medium", "High", "Critical"}
    assert set(df["severity"].unique()).issubset(valid_severities)


def test_incident_escalation_logic():
    df = generate_incidents()
    for _, row in df.iterrows():
        if row["severity"] in ("High", "Critical"):
            assert row["escalated"] is True
        else:
            assert row["escalated"] is False


def test_outcomes_shape():
    df = generate_outcomes(n_clients=100)
    assert len(df) == 100
    assert "outcome_category" in df.columns
    assert "change" in df.columns


def test_outcome_category_logic():
    df = generate_outcomes()
    for _, row in df.iterrows():
        change = row["end_wellbeing_score"] - row["start_wellbeing_score"]
        if change > 1:
            assert row["outcome_category"] == "Positive"
        elif abs(change) <= 1:
            assert row["outcome_category"] == "Maintained"
        elif change < -1:
            assert row["outcome_category"] in ("Declined", "Disengaged")


def test_outcome_change_calculation():
    df = generate_outcomes(n_clients=50)
    expected = (df["end_wellbeing_score"] - df["start_wellbeing_score"]).round(1)
    pd.testing.assert_series_equal(df["change"], expected, check_names=False)


def test_reproducibility():
    df1 = generate_kpi_data(seed=99)
    df2 = generate_kpi_data(seed=99)
    pd.testing.assert_frame_equal(df1, df2)
