# Pesa-Bank — PesaFlow Retention Intelligence

A Streamlit analytics app built for the Quantic MSBA "Communicating with Data" project.

**Business case:** PesaFlow is a fictional Nigerian mobile money platform. The Chief
Growth Officer needs to know where to focus a limited Q3 retention budget — which
customer segments, regions, and channels are churning fastest, and which active
customers are showing early warning signs of going quiet.

## Files
- `streamlit_app.py` — the Streamlit dashboard (entry point)
- `customers.csv`, `transactions.csv` — synthetic data (2,500 customers, ~21k transactions)
- `requirements.txt` — Python dependencies

## Run locally
```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Key insight the dashboard surfaces
Rural Agent Customers and Students churn at roughly 3x the rate of Salary Earners,
and Agent-Assisted/USSD signups churn more than App signups. About 45% of the
churned base is concentrated in just two of five segments, and there's a clear
45-day inactivity window where still-active customers can be caught before they churn.

## Live deployment
- **App:** https://pesa-bank-hkzh844gjdgrbtmek6run3.streamlit.app/
- **Source:** https://github.com/Anjy21/Pesa-Bank
