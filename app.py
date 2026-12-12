from flask import Flask

from app_core.auth import login_required
from app_core.db import init_app
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
init_app(app)

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"

@app.route("/login", methods=["GET", "POST"])
def login():
    return "login"

@app.route("/teste")
@login_required
def teste():
    return "teste"