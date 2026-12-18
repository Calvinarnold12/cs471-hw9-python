import os
import secrets
import string

import psycopg2
from flask import Flask, redirect, render_template_string, request

app = Flask(__name__)

STUDENT_NAME = "Calvin Arnold"
TABLE = "python_timestamp_and_random_string"

PAGE = """<!DOCTYPE html>
<html><head><title>Python Getting Started on Railway</title></head>
<body style="font-family: sans-serif; margin: 2em">
<h1>Database Output (Python)</h1>
<ul>{% for r in records %}<li>Read from DB: {{ r[0] }} {{ r[1] }}</li>{% endfor %}</ul>
</body></html>"""

FORM = """<!DOCTYPE html>
<html><head><title>DB Input (Python)</title></head>
<body style="font-family: sans-serif; margin: 2em">
<h1>Add a string to the database</h1>
<form action="/dbinput" method="post">
  <input type="text" name="userString" maxlength="50" required>
  <button type="submit">Submit</button>
</form>
</body></html>"""


def get_random_string(length=10):
    return "".join(secrets.choice(string.ascii_lowercase) for _ in range(length))


def get_connection():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set on this Railway service")
    return psycopg2.connect(url, connect_timeout=10)


@app.errorhandler(Exception)
def show_error(e):
    # Show the cause on the page and in the logs to make troubleshooting easier
    print(f"ERROR: {type(e).__name__}: {e}", flush=True)
    return f"<h1>Error</h1><pre>{type(e).__name__}: {e}</pre>", 500


def insert_row(conn, value):
    with conn.cursor() as cur:
        cur.execute(f"CREATE TABLE IF NOT EXISTS {TABLE} (tick timestamp, random_string varchar(50))")
        cur.execute(f"INSERT INTO {TABLE} VALUES (now(), %s)", (value,))


@app.route("/")
def index():
    return redirect("/database")


@app.route("/database")
def database():
    print(f"Print statement inside the Python database() function. {STUDENT_NAME}", flush=True)
    random_string = get_random_string()
    print(f"generatedString={random_string}", flush=True)
    with get_connection() as conn:
        insert_row(conn, random_string)
        with conn.cursor() as cur:
            cur.execute(f"SELECT tick, random_string FROM {TABLE} ORDER BY tick DESC")
            records = cur.fetchall()
    return render_template_string(PAGE, records=records)


@app.route("/dbinput", methods=["GET", "POST"])
def dbinput():
    if request.method == "POST":
        value = request.form.get("userString", "")[:50]
        if value:
            with get_connection() as conn:
                insert_row(conn, value)
        return redirect("/database")
    return render_template_string(FORM)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
