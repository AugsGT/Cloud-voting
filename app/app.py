from flask import Flask, request, redirect
import redis
from prometheus_client import Counter, generate_latest
import os
app = Flask(__name__)

redis_host = os.getenv("REDIS_HOST", "localhost")

r = redis.Redis(host=redis_host, port=6379, decode_responses=True)
vote_counter = Counter("votes_total", "Total votes cast", ["animal"])

def get_votes():
    cats = r.get("votes:cats") or 0
    dogs = r.get("votes:dogs") or 0
    return int(cats), int(dogs)

@app.route("/")
def index():
    cats, dogs = get_votes()
    return f"""
    <h1>Vote!</h1>
    <p>Cats: {cats}</p>
    <p>Dogs: {dogs}</p>
    <form action="/vote/cats" method="post">
        <button>Cats</button>
    </form>
    <form action="/vote/dogs" method="post">
        <button>Dogs</button>
    </form>
    """

@app.route("/vote/<animal>", methods=["POST"])
def vote(animal):
    if animal in ["cats", "dogs"]:
        r.incr(f"votes:{animal}")
        vote_counter.labels(animal=animal).inc()
    return redirect("/")

@app.route("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": "text/plain"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
