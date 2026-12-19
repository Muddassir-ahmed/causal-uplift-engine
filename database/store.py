"""SQLite works out of the box; PostgreSQL is enabled by DATABASE_URL."""
from contextlib import contextmanager
from pathlib import Path
import os
import sqlite3
import json
from datetime import datetime,timezone
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[1]

@contextmanager
def connect():
    url=os.getenv('DATABASE_URL','')
    if url:
        import psycopg
        conn=psycopg.connect(url)
    else:
        path=Path(os.getenv('SQLITE_PATH',str(ROOT/'database/uplift.sqlite3')))
        path.parent.mkdir(parents=True,exist_ok=True)
        conn=sqlite3.connect(path,timeout=15)
        conn.execute('PRAGMA foreign_keys=ON')
    try:
        yield conn, ('%s' if url else '?')
        conn.commit()
    except Exception:
        conn.rollback(); raise
    finally:
        conn.close()


def init_schema():
    with connect() as (conn,_):
        for stmt in (ROOT/'database/schema.sql').read_text().split(';'):
            if stmt.strip(): conn.execute(stmt)


def log_score(version,request,response):
    event_id=str(uuid4())
    with connect() as (conn,placeholder):
        values=(event_id,datetime.now(timezone.utc).isoformat(),version,json.dumps(request),json.dumps(response))
        conn.execute('INSERT INTO scoring_event (event_id,created_at,model_version,request_json,response_json) VALUES ('+','.join([placeholder]*5)+')',values)
    return event_id
