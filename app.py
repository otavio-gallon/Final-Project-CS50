from flask import Flask

from app_core import db, timezone

app = Flask(__name__)

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"