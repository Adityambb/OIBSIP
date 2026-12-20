from flask import Flask, render_template, request, jsonify
from password_core import Generator, strength

app=Flask(__name__)
app.config["MAX_CONTENT_LENGTH"]=4096
@app.get("/")
def index(): return render_template("password.html")

@app.post("/api/generate")
def generate():
    data=request.get_json(silent=True)
    if not isinstance(data,dict): return jsonify(error="Invalid request."),400
    types=data.get("types",[])
    if not isinstance(types,list) or any(not isinstance(t,str) for t in types):
        return jsonify(error="Select valid character types."),400
    try:
        password=Generator().generate(data.get("length"),types,data.get("exclude_ambiguous") is True)
        response=jsonify(password=password,strength=strength(len(password),len(set(types))))
        response.headers["Cache-Control"]="no-store"
        return response
    except ValueError as exc: return jsonify(error=str(exc)),400

if __name__=="__main__": app.run(host="127.0.0.1",port=5003)
