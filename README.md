# FITE4801 Personalized MPF Portfolio Recommendation Platform

Aims to turn the passive MPF default choice into a personalized, risk-matched portfolio recommendation for Hong Kong employees.

## Setup

Requires Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # also installs src/mpf in editable mode
pytest                            # run tests
streamlit run app/app.py          # run the app
```

In GitHub Codespaces, the app needs two extra flags to show in the forwarded port.
In the Ports tab, set port 8501 to Public, then open its link:

```bash
streamlit run app/app.py --server.enableCORS false --server.enableXsrfProtection false
```

## User Journey

1. User answers a behavioral risk questionnaire.
2. System maps responses to a quantitative risk aversion coefficient **λ**.
3. User selects an MPF fund provider.
4. Backend computes risk/return characteristics of all funds under that provider.
5. Optimizer generates a personalized portfolio using user **λ** and fund data.
6. Platform shows recommended allocation vs the provider's default option.

## Three Core Functions and Evaluation

### 1) Behavioral Risk Profiling
- Scenario-based questions produce a quantitative risk aversion coefficient **λ**.

### 2) Fund Risk/Return Analysis
- Historical MPFA data is used to estimate expected return and volatility for each fund.

### 3) Portfolio Optimization
- Efficient frontier and utility maximization:
  - **U = E(Rₚ) − ½λσₚ²**
- Output: personalized allocation for the selected provider's available funds.

### Evaluation
- Historical backtest of optimized portfolio vs the same provider's default option.
- Metrics:
  - Return
  - Volatility
  - Sharpe ratio
  - Maximum drawdown

## Research Split

| Research Area | What to Investigate |
|---|---|
| 1. Questionnaire & λ | Question design, mapping answers to continuous λ, validation method
| 2. Providers & Data | Which 3–4 providers to cover, data sources, MPFA data quality
| 3. Evaluation Method | Backtest period, rebalancing, fees, metrics, comparison criteria
| 4. Web Architecture | Frontend/backend/database stack and system design
