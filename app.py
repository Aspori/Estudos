import json
import os
import re
import secrets
import sqlite3

from flask import Flask, Response, g, jsonify, request, send_from_directory

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DB_PATH", os.path.join(HERE, "data", "roadmap.db"))
PASSWORD = os.environ.get("APP_PASSWORD", "")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

app = Flask(__name__, static_folder=os.path.join(HERE, "static"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS done (topic TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS custom (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    module INTEGER NOT NULL,
    topic TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT NOT NULL,
    hours REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
"""


def db():
    if "db" not in g:
        os.makedirs(os.path.dirname(os.path.abspath(DB_PATH)), exist_ok=True)
        g.db = sqlite3.connect(DB_PATH)
        g.db.executescript(SCHEMA)
    return g.db


@app.teardown_appcontext
def close_db(_):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()


@app.before_request
def require_login():
    if not PASSWORD:
        return None  # sem senha: só para uso local
    auth = request.authorization
    if auth and secrets.compare_digest(auth.password or "", PASSWORD):
        return None
    return Response("Login necessário", 401,
                    {"WWW-Authenticate": 'Basic realm="Roadmap IA"'})


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/state")
def get_state():
    conn = db()
    done = {t: True for (t,) in conn.execute("SELECT topic FROM done")}
    custom = {}
    for module, topic in conn.execute("SELECT module, topic FROM custom ORDER BY id"):
        custom.setdefault(str(module), []).append(topic)
    log = [{"d": d, "h": h} for d, h in
           conn.execute("SELECT day, hours FROM log ORDER BY day, id")]
    row = conn.execute("SELECT value FROM settings WHERE key = 'ui'").fetchone()
    ui = json.loads(row[0]) if row else {}
    return jsonify(done=done, custom=custom, log=log,
                   open=ui.get("open", {}), hide=ui.get("hide", False))


@app.put("/api/state")
def put_state():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON inválido"), 400
    try:
        done = [t for t, v in data.get("done", {}).items() if v]
        custom = [(int(m), t) for m, ts in data.get("custom", {}).items() for t in ts]
        log = [(e["d"], float(e["h"])) for e in data.get("log", [])]
        ui = {"open": {str(k): bool(v) for k, v in data.get("open", {}).items()},
              "hide": bool(data.get("hide"))}
        ok = (all(isinstance(t, str) and len(t) <= 300 for t in done)
              and all(isinstance(t, str) and 0 < len(t) <= 300 for _, t in custom)
              and all(isinstance(d, str) and DATE.match(d) and 0 < h <= 24 for d, h in log)
              and len(done) + len(custom) + len(log) <= 20000)
        if not ok:
            raise ValueError
    except (AttributeError, KeyError, TypeError, ValueError):
        return jsonify(error="dados inválidos"), 400

    conn = db()
    with conn:  # tudo numa transação: ou salva tudo ou nada
        conn.execute("DELETE FROM done")
        conn.executemany("INSERT INTO done (topic) VALUES (?)", [(t,) for t in done])
        conn.execute("DELETE FROM custom")
        conn.executemany("INSERT INTO custom (module, topic) VALUES (?, ?)", custom)
        conn.execute("DELETE FROM log")
        conn.executemany("INSERT INTO log (day, hours) VALUES (?, ?)", log)
        conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('ui', ?)",
                     (json.dumps(ui),))
    return jsonify(ok=True)


if __name__ == "__main__":
    if not PASSWORD:
        print("AVISO: APP_PASSWORD não definida. Use só no seu computador.")
    app.run(port=int(os.environ.get("PORT", 5000)))
