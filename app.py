import os
import threading
import webbrowser

from flask import send_from_directory

from resume_api import app


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
URL = "http://localhost:8000"


@app.route("/")
def home():
    return send_from_directory(BASE_DIR, "index.html")


def open_browser():
    webbrowser.open(URL)


if __name__ == "__main__":
    print(f"Starting Resume Analyzer at {URL} ...")
    threading.Timer(1.0, open_browser).start()
    app.run(port=8000, debug=True, use_reloader=False)
