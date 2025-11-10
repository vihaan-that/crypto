#!/usr/bin/env python3
"""Simple Flask app that returns 'hello'.

Supports optional TLS by setting environment variables CERT_FILE and KEY_FILE and PORT.
Run examples:
  # plain HTTP
  python3 app.py

  # TLS using cert/key
  CERT_FILE=./scripts/certs/rsa3072.crt KEY_FILE=./scripts/certs/rsa3072.key PORT=8443 python3 app.py

"""
import os
from flask import Flask

app = Flask(__name__)


@app.route("/")
def hello():
    return "hello"


def run():
    port = int(os.environ.get("PORT", "5000"))
    cert = os.environ.get("CERT_FILE")
    key = os.environ.get("KEY_FILE")
    if cert and key:
        ssl_context = (cert, key)
        print(f"Starting TLS Flask server on 0.0.0.0:{port} using cert={cert}")
        app.run(host="0.0.0.0", port=port, ssl_context=ssl_context)
    else:
        print(f"Starting plain Flask server on 0.0.0.0:{port}")
        app.run(host="0.0.0.0", port=port)


if __name__ == "__main__":
    run()
