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
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 🟢 Fetch vendor profile info
    cursor.execute("SELECT * FROM vendor_users WHERE user_id = %s", (user_id,))
    vendor = cursor.fetchone()

    if not vendor:
        cursor.close()
        conn.close()
        return jsonify({"error": "User not found"}), 404

    user_profile = {
        "name": vendor["email"].split("@")[0].title(),
        "user_id": vendor["user_id"],
        "profile_url": f"https://ui-avatars.com/api/?name={vendor['email'].split('@')[0]}"
    }

    # 🟢 Fetch vendor holdings
    cursor.execute("SELECT * FROM vendor_portfolio WHERE user_id = %s", (user_id,))
    rows = cursor.fetchall()

    if not rows:
        cursor.close()
        conn.close()
        return jsonify({ "user": user_profile, "holdings": [] })

    from instrument_master import instrument_data

    kite = get_kite(user_id, suppress_exceptions=True)
    if not kite:
        print(f"[KITE ERROR] Could not fetch token for user: {user_id}. Quotes and margins will be skipped.")

    results = []
    for row in rows:
        symbol = row["symbol"]
        exchange = row["exchange"]
        quantity = int(row["quantity"])
        buy_price = float(row["buy_price"])

        ltp = buy_price
        prev_close = 0
        margin_required = 0
        span = 0
        exposure = 0
        leverage = 0

        if kite:
            full = f"{exchange}:{symbol}"
            try:
                quote = kite.quote([full])[full]
                ltp = quote["last_price"]
                prev_close = quote["ohlc"]["close"]
            except Exception as e:
                print(f"[QUOTE ERROR] {symbol} => {e}")

            try:
                margin_payload = [{
                    "exchange": exchange,
                    "tradingsymbol": symbol,
                    "transaction_type": "BUY",
                    "variety": "regular",
                    "product": "NRML",
                    "order_type": "MARKET",
                    "quantity": quantity,
                    "price": float(ltp) if ltp else 1.0
                }]

                margin_res = kite.order_margins(margin_payload)
                margin_required = margin_res[0].get("total", 0)
                span = margin_res[0].get("data", {}).get("span", 0)
                exposure = margin_res[0].get("data", {}).get("exposure", 0)

                if not margin_required:
                    margin_payload[0]["product"] = "MIS"
                    margin_res = kite.order_margins(margin_payload)
                    margin_required = margin_res[0].get("total", 0)
                    span = margin_res[0].get("data", {}).get("span", 0)
                    exposure = margin_res[0].get("data", {}).get("exposure", 0)

                if margin_required > 0:
                    leverage = round((ltp * quantity) / margin_required, 2)

            except Exception as e:
                print(f"[MARGIN ERROR] {symbol} => {e}")
                margin_required = 0

        investment = round(buy_price * quantity, 2)
        current_value = round(ltp * quantity, 2)
        pnl = round(current_value - investment, 2)
        return_pct = round((pnl / investment) * 100, 2) if investment > 0 else 0
        day_change = round(ltp - prev_close, 2) if prev_close else 0
        day_change_pct = round((ltp - prev_close) / prev_close * 100, 2) if prev_close else 0

        results.append({
            "symbol": symbol,
            "exchange": exchange,
            "buy_price": buy_price,
            "quantity": quantity,
            "lots": quantity,
            "investment": investment,
            "current_value": current_value,
            "pnl": pnl,
            "return_pct": return_pct,
            "day_change": day_change,
            "day_change_pct": day_change_pct,
            "margin_required": margin_required,
            "span_margin": span,
            "exposure_margin": exposure,
            "leverage": leverage,
            "source": "Manual"
        })

    cursor.close()
    conn.close()

    # 🟢 Return both user + holdings
    return jsonify({
        "user": user_profile,
        "holdings": results
    })


# Other routes (unchanged)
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
