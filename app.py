from flask import Flask, jsonify, request

app = Flask(__name__)

@app.get("/api/certificates")
def certificates():
    pass

@app.get("/api/findings")
def findings():
    pass