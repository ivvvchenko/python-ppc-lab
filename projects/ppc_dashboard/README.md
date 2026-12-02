# DeskNest PPC dashboard – Streamlit (reference project for Module 17)

```bash
cd projects/ppc_dashboard
pip install -r requirements.txt
streamlit run app.py          # opens http://localhost:8501
python -m pytest -q           # tests for the data logic
```

* Data logic: `dashboard_lib.py` (pure pandas, tested). Interface: `app.py`.
* Optional password: copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.
* Deploy: push to GitHub → share.streamlit.io → *Create app* → pick `app.py`; paste the secrets in the app's settings.
  The app reads sample data from `../../data`; when you deploy, copy the two CSV files next to `app.py`
  and change `DATA` in `app.py` to `Path(__file__).parent / "data"`.
