import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("APP_SECRET_KEY", "dev-secret-change-me")

@app.route("/healthz")
def healthz():
    return "ok", 200

@app.route("/", methods=["GET"])
def home():
    return render_template("registration.html")

@app.route("/start", methods=["POST"])
def start():
    name = (request.form.get("name") or "").strip()
    if not name:
        return redirect(url_for("home"))
    session.clear()
    session["player"] = name
    session["stats"] = {"best_score": 0, "best_tile": 0, "games": 0}
    return redirect(url_for("game"))

@app.route("/game", methods=["GET"])
def game():
    if "player" not in session:
        return redirect(url_for("home"))
    stats = session.get("stats", {"best_score": 0, "best_tile": 0, "games": 0})
    return render_template(
        "greetings.html",
        name=session["player"],
        best_score=stats["best_score"],
        best_tile=stats["best_tile"],
        games=stats["games"],
    )

@app.route("/result", methods=["POST"])
def result():
    """
    Client posts JSON after each game or when a new best is reached.
    Body: { "score": int, "bestTile": int, "isGameOver": bool }
    """
    if "player" not in session:
        return jsonify({"error": "no session"}), 400
    data = request.get_json(force=True, silent=True) or {}
    score = int(data.get("score", 0))
    best_tile = int(data.get("bestTile", 0))
    is_over = bool(data.get("isGameOver", False))

    stats = session.get("stats", {"best_score": 0, "best_tile": 0, "games": 0})
    if score > stats.get("best_score", 0):
        stats["best_score"] = score
    if best_tile > stats.get("best_tile", 0):
        stats["best_tile"] = best_tile
    if is_over:
        stats["games"] = stats.get("games", 0) + 1

    session["stats"] = stats
    return jsonify(stats), 200

@app.route("/reset", methods=["POST"])
def reset():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
