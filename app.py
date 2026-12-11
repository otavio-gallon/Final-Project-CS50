from flask import Flask

from app_core.db import init_app
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
init_app(app)

@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"