# vendor.py
from flask import Blueprint, request, jsonify
from db import get_db_connection
from kite_client import get_kite

vendor_bp = Blueprint('vendor', __name__)

@vendor_bp.route("/api/vendor/add-user", methods=["POST"])
def add_vendor_user():
    data = request.json
    email = data.get("email")
    contact = data.get("contact_number")
    user_id = data.get("user_id")

    if not email or not contact or not user_id:
        return jsonify({"error": "Missing fields"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO vendor_users (email, contact_number, user_id)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE email = %s, contact_number = %s
        """, (email, contact, user_id, email, contact))
        conn.commit()
    finally:
        cursor.close()
        conn.close()

    return jsonify({"message": "Vendor user added successfully"})


@vendor_bp.route("/api/vendor/holdings/<user_id>", methods=["GET"])
def get_vendor_holdings(user_id):
    try:
        kite = get_kite(user_id)
        holdings = kite.holdings()
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT symbol, lots FROM holding_config WHERE user_id = %s", (user_id,))
    lots_map = {row["symbol"]: row["lots"] for row in cursor.fetchall()}
    cursor.close()
    conn.close()

    result = []
    for h in holdings:
        symbol = h["tradingsymbol"]
        ltp = h["last_price"]
        prev_close = h.get("close_price", 0)
        buy_price = h["average_price"]
        quantity = h["quantity"]
        lots = lots_map.get(symbol) or 1

        investment = round(buy_price * lots, 2)
        current_value = round(ltp * lots, 2)
        pnl = round(current_value - investment, 2)
        return_pct = round(((ltp - buy_price) / buy_price) * 100, 2) if buy_price > 0 else None
        day_change = round(ltp - prev_close, 2) if prev_close > 0 else None
        day_change_pct = round((ltp - prev_close) / prev_close * 100, 2) if prev_close > 0 else None

        result.append({
            "symbol": symbol,
            "buy_price": buy_price,
            "quantity": quantity,
            "lots": lots,
            "investment": investment,
            "last_price": ltp,
            "current_value": current_value,
            "pnl": pnl,
            "return_pct": return_pct,
            "day_change": day_change,
            "day_change_pct": day_change_pct,
        })


    return jsonify(result)

@vendor_bp.route("/api/vendor/find-user")
def find_user():
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify([])

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT user_id, email, contact_number
        FROM vendor_users
        WHERE user_id LIKE %s OR email LIKE %s OR contact_number LIKE %s
        LIMIT 5
    """, (f"%{query}%", f"%{query}%", f"%{query}%"))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify(rows)

@vendor_bp.route("/api/vendor/<user_id>/add-stock", methods=["POST"])
def add_stock_to_vendor(user_id):
    data = request.json
    symbol = data.get("symbol")
    exchange = data.get("exchange", "NSE")
    quantity = data.get("quantity")
    buy_price = data.get("buy_price")

    if not symbol or not quantity or not buy_price:
        return jsonify({"error": "Missing fields"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO vendor_portfolio (user_id, symbol, exchange, quantity, buy_price)
        VALUES (%s, %s, %s, %s, %s)
    """, (user_id, symbol, exchange, quantity, buy_price))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "Stock added to vendor portfolio."})

@vendor_bp.route("/api/vendor/portfolio/<user_id>", methods=["GET"])
def get_vendor_portfolio(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT symbol, exchange, quantity, buy_price
        FROM vendor_portfolio
        WHERE user_id = %s
    """, (user_id,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(rows)

@vendor_bp.route("/api/vendor/all", methods=["GET"])
def list_all_vendors():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM vendor_users")
    vendors = cursor.fetchall()

    result = []
    for vendor in vendors:
        uid = vendor["user_id"]

        # Get total investment (from vendor_portfolio)
        cursor.execute("""
            SELECT SUM(quantity * buy_price) AS investment
            FROM vendor_portfolio
            WHERE user_id = %s
        """, (uid,))
        inv_row = cursor.fetchone()
        investment = inv_row["investment"] or 0

        result.append({
            "user_id": uid,
            "email": vendor["email"],
            "contact_number": vendor["contact_number"],
            "investment": round(investment, 2)
        })

    cursor.close()
    conn.close()
    return jsonify(result)
