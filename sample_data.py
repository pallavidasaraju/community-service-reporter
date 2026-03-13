"""
Synthetic community service performance data generator.
Produces realistic KPI, incident, outcomes, and safeguarding datasets
for a community mental health and social services charity.
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_programmes():
    """Return community service programme areas."""
    return [
        "Mental Health Support", "Housing & Homelessness",
        "Employment & Skills", "Social Inclusion",
        "Substance Misuse Recovery", "Crisis Intervention",
        "Family Support", "Youth Services",
    ]


def generate_kpi_data(months=12, seed=42):
    """Generate monthly KPI performance data across programmes."""
    rng = np.random.default_rng(seed)
    programmes = generate_programmes()
    end = datetime(2026, 3, 1)
    dates = [end - timedelta(days=30 * i) for i in range(months)][::-1]

    rows = []
    for prog in programmes:
        base_referrals = rng.integers(30, 120)
        base_active = rng.integers(50, 200)
        base_outcomes = rng.uniform(55, 85)
        base_satisfaction = rng.uniform(70, 95)
        for i, dt in enumerate(dates):
            trend = i * rng.uniform(-0.1, 0.3)
            rows.append({
                "date": dt.strftime("%Y-%m"),
                "programme": prog,
                "new_referrals": int(max(5, base_referrals + rng.normal(0, 8))),
                "active_clients": int(max(10, base_active + trend * 3 + rng.normal(0, 10))),
                "positive_outcomes_pct": round(min(100, max(20, base_outcomes + trend + rng.normal(0, 4))), 1),
                "client_satisfaction_pct": round(min(100, max(40, base_satisfaction + rng.normal(0, 3))), 1),
                "avg_wait_days": int(max(1, rng.exponential(14))),
                "dna_rate_pct": round(max(0, rng.normal(12, 4)), 1),
                "sessions_delivered": int(max(10, rng.poisson(80))),
                "staff_utilisation_pct": round(min(100, max(50, rng.normal(78, 8))), 1),
            })
    return pd.DataFrame(rows)


def generate_incidents(n_incidents=200, seed=42):
    """Generate incident records for trend analysis."""
    rng = np.random.default_rng(seed)
    programmes = generate_programmes()
    categories = [
        "Safeguarding Concern", "Self-Harm Risk", "Violence/Aggression",
        "Missing Person", "Medication Error", "Property Damage",
        "Verbal Abuse", "Data Breach", "Near Miss",
    ]
    severities = ["Low", "Medium", "High", "Critical"]
    end = datetime(2026, 3, 13)

    rows = []
    for i in range(n_incidents):
        dt = end - timedelta(days=int(rng.integers(0, 365)))
        severity = rng.choice(severities, p=[0.4, 0.35, 0.2, 0.05])
        rows.append({
            "incident_id": f"INC{10000 + i}",
            "date": dt.strftime("%Y-%m-%d"),
            "programme": rng.choice(programmes),
            "category": rng.choice(categories),
            "severity": severity,
            "resolved": rng.choice([True, False], p=[0.85, 0.15]),
            "days_to_resolve": int(max(0, rng.exponential(5))) if severity != "Critical" else int(max(0, rng.exponential(2))),
            "escalated": severity in ("High", "Critical"),
        })
    return pd.DataFrame(rows)


def generate_outcomes(n_clients=300, seed=42):
    """Generate client outcomes data for service evaluation."""
    rng = np.random.default_rng(seed)
    programmes = generate_programmes()
    outcome_types = ["Positive", "Maintained", "Declined", "Disengaged"]

    rows = []
    for i in range(n_clients):
        start_score = round(rng.uniform(1, 8), 1)
        end_score = round(max(0, min(10, start_score + rng.normal(1.5, 2))), 1)
        outcome = (
            "Positive" if end_score > start_score + 1
            else "Maintained" if abs(end_score - start_score) <= 1
            else "Declined" if end_score < start_score - 1
            else "Disengaged"
        )
        rows.append({
            "client_id": f"CL{20000 + i}",
            "programme": rng.choice(programmes),
            "start_wellbeing_score": start_score,
            "end_wellbeing_score": end_score,
            "change": round(end_score - start_score, 1),
            "outcome_category": outcome,
            "sessions_attended": int(max(1, rng.poisson(8))),
            "goals_achieved": int(max(0, rng.binomial(5, 0.6))),
            "goals_set": 5,
        })
    return pd.DataFrame(rows)


if __name__ == "__main__":
    kpi = generate_kpi_data()
    incidents = generate_incidents()
    outcomes = generate_outcomes()
    print(f"KPI data: {kpi.shape}")
    print(f"Incidents: {incidents.shape}")
    print(f"Outcomes: {outcomes.shape}")
