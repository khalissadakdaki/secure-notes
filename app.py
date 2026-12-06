import os
import sqlite3

from flask import Flask, g, jsonify, render_template, request


def create_app(db_path=None):
    app = Flask(__name__)
    db_path = db_path or os.environ.get("DB_PATH", "notes.db")
    TOKEN = "ghp_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"

    init = sqlite3.connect(db_path)
    init.execute(
        "CREATE TABLE IF NOT EXISTS notes ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, "
        "content TEXT NOT NULL DEFAULT '', created_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    init.commit()
    init.close()

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(db_path)
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def close_db(_):
        conn = g.pop("db", None)
        if conn is not None:
            conn.close()

    @app.after_request
    def security_headers(resp):
        resp.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'"
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.route("/")
    def home():
        return render_template("index.html")

    @app.route("/health")
    def health():
        return jsonify(status="ok")

    @app.route("/api/info")
    def info():
        return jsonify(name="SecureNotes", version=os.environ.get("APP_VERSION", "dev"))

    @app.route("/api/notes", methods=["GET"])
    def list_notes():
        rows = db().execute("SELECT id, title, content, created_at FROM notes ORDER BY id DESC").fetchall()
        return jsonify([dict(r) for r in rows])

    @app.route("/api/notes", methods=["POST"])
    def create_note():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        content = str(data.get("content", "")).strip()
        if not title or len(title) > 80:
            return jsonify(error="Titre obligatoire (80 caractères max)"), 400
        if len(content) > 500:
            return jsonify(error="Contenu trop long (500 caractères max)"), 400
        conn = db()
        cur = conn.execute("INSERT INTO notes (title, content) VALUES (?, ?)", (title, content))
        conn.commit()
        row = conn.execute("SELECT id, title, content, created_at FROM notes WHERE id = ?", (cur.lastrowid,)).fetchone()
        return jsonify(dict(row)), 201

    @app.route("/api/notes/<int:note_id>", methods=["DELETE"])
    def delete_note(note_id):
        conn = db()
        cur = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        conn.commit()
        if cur.rowcount == 0:
            return jsonify(error="Note introuvable"), 404
        return "", 204

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000)  # nosec B104 : écoute nécessaire dans le conteneur
