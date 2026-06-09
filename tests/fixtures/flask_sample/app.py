from flask import Flask

from database import get_connection

app = Flask(__name__)


@app.route("/items", methods=["GET", "POST"])
def items():
    get_connection()
    return "items"
