import sqlite3
import os
from flask import Flask, render_template, jsonify, abort

app = Flask(__name__)

# ── Path to your database ────────────────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "Database.db")


def get_db_connection():
    """Open a connection with Row factory so columns are accessible by name."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_all_tables():
    """Return a list of all user-created table names in the database."""
    conn = get_db_connection()
    cur = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
    tables = [row["name"] for row in cur.fetchall()]
    conn.close()
    return tables


# ── HTML routes ──────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Redirect root to the first table."""
    tables = get_all_tables()
    if not tables:
        return "No tables found in the database.", 404
    return render_template("index.html", tables=tables, active_table=None, columns=[], rows=[])


@app.route("/table/<table_name>")
def view_table(table_name):
    """Render the selected table."""
    tables = get_all_tables()

    # Safety check – only allow actual table names
    if table_name not in tables:
        abort(404)

    conn = get_db_connection()
    cur = conn.execute(f'SELECT * FROM "{table_name}"')
    rows = cur.fetchall()
    columns = [description[0] for description in cur.description] if cur.description else []
    conn.close()

    return render_template(
        "index.html",
        tables=tables,
        active_table=table_name,
        columns=columns,
        rows=[list(row) for row in rows],
    )


# ── JSON API (optional, useful for async loading) ────────────────────────────

@app.route("/api/tables")
def api_tables():
    return jsonify(get_all_tables())


@app.route("/api/table/<table_name>")
def api_table(table_name):
    tables = get_all_tables()
    if table_name not in tables:
        abort(404)

    conn = get_db_connection()
    cur = conn.execute(f'SELECT * FROM "{table_name}"')
    rows = cur.fetchall()
    columns = [d[0] for d in cur.description] if cur.description else []
    conn.close()

    return jsonify({
        "table": table_name,
        "columns": columns,
        "rows": [list(r) for r in rows],
        "count": len(rows),
    })


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
