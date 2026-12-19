"""Reproduce the complete analysis, models, database and dashboard."""
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
COMMANDS=[['-m','src.audit_data','--input','data/raw/hillstrom.csv','--output','reports/data_audit.json'],
          ['-m','src.eda'],['-m','src.experiment_analysis'],['-m','src.train'],
          ['dashboard/build.py'],['-m','database.ingestion']]
if __name__=='__main__':
    for args in COMMANDS:subprocess.run([sys.executable,*args],cwd=ROOT,check=True)
