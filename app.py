import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from flask import Flask, jsonify, render_template, request
from hindsight_client import Hindsight

app = Flask(__name__)
BANK = os.getenv("HINDSIGHT_BANK", "fuelrescue-demo")
memory = Hindsight(base_url=os.getenv("HINDSIGHT_URL", "https://api.hindsight.vectorize.io"),
                   api_key=os.getenv("HINDSIGHT_API_KEY"))

# Sample data. Replace with real partner bunks.
# The Hindsight client must always run on the same thread.
worker = ThreadPoolExecutor(max_workers=1)

def on_memory_thread(fn, **kwargs):
    return worker.submit(fn, **kwargs).result()

BUNKS = [
    {"name": "Sri Lakshmi Fuels", "km": 0.8, "fee": 40},
    {"name": "Highway Star Bunk", "km": 1.9, "fee": 60},
    {"name": "City Care Petroleum", "km": 3.2, "fee": 80},
]
SCHEMA = {
    "type": "object",
    "properties": {
        "vehicle": {"type": "string", "description": "Rider's usual vehicle, or empty"},
        "avoid": {"type": "array", "items": {"type": "string"},
                  "description": "Only bunks with a recorded failed delivery. Empty if none is recorded."},
        "has_history": {"type": "boolean", "description": "True only if past requests are recorded"},
        "reason": {"type": "string", "description": "One short sentence for the rider"},
    },
    "required": ["vehicle", "avoid", "has_history", "reason"],
}

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/find")
def find():
    data = request.get_json()
    learned = {"vehicle": "", "avoid": [], "reason": "Memory is off, so bunks are sorted by distance."}
    if data.get("memory"):
        query = (f"A rider near '{data['place']}' needs petrol at {datetime.now():%H:%M}; "
                 f"time of day given by rider: {data['when']}. Based only on past requests, what is "
                 f"their usual vehicle and which of these bunks should be avoided now: "
                 f"{', '.join(b['name'] for b in BUNKS)}? Say so if there is no history.")
        try:
            learned = on_memory_thread(memory.reflect, bank_id=BANK, query=query, response_schema=SCHEMA).structured_output or learned
        except Exception as e:
            app.logger.exception("reflect failed")
            learned["reason"] = f"Memory unavailable ({type(e).__name__}). Sorted by distance."
    if not learned.get("has_history"):
        learned["avoid"] = []
    bunks = sorted(BUNKS, key=lambda b: (b["name"] in learned["avoid"], b["km"]))
    return jsonify(bunks=bunks, **learned)

@app.post("/api/outcome")
def outcome():
    d = request.get_json()
    result = "delivered successfully" if d["ok"] else "failed to deliver"
    note = (f"Rider with vehicle {d['vehicle'] or 'unknown'} requested petrol near {d['place']} "
            f"({d['when']}). {d['bunk']} {result}.")
    try:
        on_memory_thread(memory.retain, bank_id=BANK, content=note, context="roadside fuel request")
    except Exception as e:
        app.logger.exception("retain failed")
        return jsonify(error=f"Not saved ({type(e).__name__}). See the PowerShell window for details."), 502
    return jsonify(saved=note)

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")
