from kiteconnect import KiteConnect
import os
from db import get_db_connection

def get_kite(user_id, suppress_exceptions=False):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT access_token FROM users WHERE user_id = %s", (user_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()

        if not result:
            print(f"[KITE ERROR] No access_token found for user: {user_id}")
            if suppress_exceptions:
                return None
            raise Exception("User not authenticated")

        kite = KiteConnect(api_key=os.getenv("KITE_API_KEY"))
        kite.set_access_token(result["access_token"])

        # Test token validity
        kite.profile()

        return kite

    except Exception as e:
        print(f"[KITE ERROR] Failed to initialize Kite client for {user_id}: {e}")
        if suppress_exceptions:
            return None
        raise
