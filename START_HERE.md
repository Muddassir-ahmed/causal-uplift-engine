# Start here

1. Extract the ZIP to a normal folder.
2. Open `dashboard/index.html` in your browser. The offline dashboard is already populated with actual results.
3. Read `README.md` for setup, then run `setup_windows.bat` and `run_windows.bat` if you want live scoring. Python 3.12 and internet for package installation are required.
4. Read `reports/final_results.md`, `docs/phase_notes.md` and `docs/interview_preparation.md`. Use `docs/resume_ready.md` for truthful resume bullets.
5. Run `python run_all.py` using the project's virtual environment to reproduce the analysis. Run `python -m unittest discover -s tests -v` to reproduce the automated checks.

The project is a complete local demonstration with trained models and tested SQLite/API integration. PostgreSQL/Docker are configured but not run here, and the native Power BI file is a manual build from the included instructions and BI tables. The model did not demonstrate superior personalized targeting on the test split; this is documented rather than hidden.
