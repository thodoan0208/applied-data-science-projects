# Local validation record
- Four CLI demo pipelines executed successfully with Python 3.12, NumPy 2.3.5, Pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0 and Matplotlib 3.10.8.
- All code cells of all four generated notebooks executed sequentially in local Python namespaces. Notebook GUI / Google Colab runtime not tested.
- Four unittest checks passed: M5 lag and zero-aware WAPE/MAPE, Olist as-of snapshot, FastAPI test client (valid/invalid request), experiment randomisation sanity and FMCG reconciliation.
- FastAPI testing via TestClient only; no public URL deployed. Generated model artifact omitted from distribution; python run_all.py recreates it.
- Public Kaggle data not downloaded; adapters, optional XGBoost/LightGBM, Docker build, and Power BI DAX execution not validated in this environment.
- The CI workflow is provided; it has not yet run on GitHub. All displayed metrics describe seeded synthetic data.
