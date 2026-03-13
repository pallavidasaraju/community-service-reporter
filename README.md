# Community Service Performance Reporter

A Streamlit-based proof-of-concept demonstrating community service performance reporting: KPI tracking, incident trend analysis, client outcomes monitoring, and automated report generation.

Built for the **Reporting Analyst** role at **Community Links**.

## Features

- **KPI Dashboard** — Track referrals, active clients, positive outcomes, satisfaction, DNA rates across programme areas
- **Incident Trends** — Monthly incident counts by severity, category breakdown, resolution metrics
- **Client Outcomes** — Pre/post wellbeing scores, outcome categories, goals achieved, programme comparison
- **Report Summary** — Automated monthly performance summary with key metrics and programme comparison table

## Tech Stack

- **Python** — Core language
- **Streamlit** — Interactive dashboard framework
- **Pandas / NumPy** — Data processing and analysis
- **Plotly** — Interactive visualizations
- **Synthetic Data** — Realistic community service dataset with 8 programme areas

## Quick Start

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Running Tests

```bash
pytest tests/ -v
```

## Project Structure

```
community-service-reporter/
├── app.py              # Streamlit dashboard application
├── sample_data.py      # Synthetic community service data generator
├── requirements.txt    # Python dependencies
├── README.md           # This file
└── tests/
    └── test_service_reporter.py  # Unit tests for data pipeline
```

## Author

**Pallavi Dasaraju** — [GitHub](https://github.com/pallavidasaraju) | [LinkedIn](https://www.linkedin.com/in/pallavi-dasaraju-4442a73b6/)
