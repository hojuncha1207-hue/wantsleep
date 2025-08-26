import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Optional Redis for persistence across restarts
REDIS_URL = os.environ.get("REDIS_URL")
redis_client = None
if REDIS_URL:
    try:
        import redis  # type: ignore
        redis_client = redis.from_url(REDIS_URL, decode_responses=True)
    except Exception as e:
        print("Redis import/connection failed:", e)

app = Flask(__name__, static_folder='static', static_url_path='/static')
CORS(app)

# In-memory fallback (lost on restart). Use Redis in production.
ORDERS = {}

def save_order(user_id: str, data: dict):
    payload = json.dumps(data, ensure_ascii=False)
    if redis_client:
        redis_client.set(user_id, payload)
    else:
        ORDERS[user_id] = payload

def load_order(user_id: str):
    if redis_client:
        res = redis_client.get(user_id)
        return res
    return ORDERS.get(user_id)

@app.route("/api/health")
def health():
    return jsonify({"ok": True})

@app.route("/api/create-order", methods=["POST"])
def create_order():
    try:
        data = request.get_json(force=True, silent=False) or {}
    except Exception:
        return jsonify({"success": False, "error": "invalid JSON"}), 400

    user_id = (data.get("userId") or "").strip()
    items = data.get("items") or []
    ts = data.get("orderTimestamp")

    if not user_id or not isinstance(items, list) or len(items) == 0:
        return jsonify({"success": False, "error": "invalid payload"}), 400

    order = {
        "orderId": f"ORD-{user_id}",
        "userId": user_id,
        "items": items,
        "orderTimestamp": ts,
    }
    save_order(user_id, order)

    return jsonify({"success": True, "orderId": order["orderId"]})

@app.route("/api/order", methods=["GET"])
def get_order():
    user_id = request.args.get("user_id", "").strip()
    if not user_id:
        return jsonify({"success": False, "error": "missing user_id"}), 400

    raw = load_order(user_id)
    if not raw:
        return jsonify({"success": False, "error": "NOT_FOUND"}), 404

    try:
        order = json.loads(raw)
    except Exception:
        return jsonify({"success": False, "error": "CORRUPTED"}), 500

    return jsonify({"success": True, "data": order})

# Serve simple static files (index.html, order-check.html)
@app.route("/")
def root():
    return send_from_directory(".", "index.html")

@app.route("/order-check")
def order_check_page():
    return send_from_directory(".", "order-check.html")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "10000")), debug=True)
