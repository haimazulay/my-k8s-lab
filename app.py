import os
from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/")
def home():
    return jsonify({
        "app": "my-k8s-lab",
        "message": os.getenv("APP_MESSAGE", "default message"),
        "env": os.getenv("APP_ENV", "local"),
        "api_token": os.getenv("API_TOKEN", "no-token")
    })

@app.get("/healthz")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
