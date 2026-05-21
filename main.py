from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)

VALID_API_KEYS = {
    "skinz": "active"
}

def validate_api_key(api_key):
    if not api_key:
        return {"error": "API key is missing", "status_code": 401}

    if api_key not in VALID_API_KEYS:
        return {"error": "Invalid API key", "status_code": 401}

    status = VALID_API_KEYS[api_key]

    if status == "inactive":
        return {"error": "API key is changed", "status_code": 403}

    if status == "banned":
        return {"error": "API key is banned", "status_code": 403}

    return {"valid": True}


# ✅ API الجديد للمعلومات
def get_player_info(player_id):
    try:
        url = f"https://fffinfo.tsunstudio.pw/get?uid={player_id}"

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        resp = requests.get(url, headers=headers, timeout=10)

        if resp.status_code == 200:
            data = resp.json()

            account_info = data.get("AccountInfo", {})

            return {
                "nickname": account_info.get("AccountName", "Unknown"),
                "level": account_info.get("AccountLevel", 0),
                "likes": account_info.get("AccountLikes", 0),
                "region": account_info.get("AccountRegion", "Unknown"),
                "create_time": account_info.get("AccountCreateTime", "Unknown"),
                "last_login": account_info.get("AccountLastLogin", "Unknown")
            }

    except Exception as e:
        print(f"Error fetching player info: {e}")

    return {
        "nickname": "Unknown",
        "level": 0,
        "likes": 0,
        "region": "Unknown",
        "create_time": "Unknown",
        "last_login": "Unknown"
    }


def check_banned(player_id):
    url = f"https://ff.garena.com/api/antihack/check_banned?lang=en&uid={player_id}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Linux; Android 10)",
        "Accept": "application/json, text/plain, */*",
        "referer": "https://ff.garena.com/en/support/",
        "x-requested-with": "B6FksShzIgjfrYImLpTsadjS86sddhFH"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)

        if response.status_code == 200:

            data = response.json().get("data", {})

            is_banned = data.get("is_banned", 0)
            period = data.get("period", 0)

            # ✅ جلب معلومات اللاعب
            player_info = get_player_info(player_id)

            result = {
                "credits": "skinz",
                "uid": player_id,
                "nickname": player_info["nickname"],
                "level": player_info["level"],
                "likes": player_info["likes"],
                "region": player_info["region"],
                "account_create_time": player_info["create_time"],
                "last_login": player_info["last_login"],
                "ban_period": period,
                "status": "BANNED" if is_banned else "NOT BANNED"
            }

            return Response(
                json.dumps(result, ensure_ascii=False, indent=2),
                mimetype="application/json"
            )

        else:
            return Response(
                json.dumps({
                    "error": "Failed to fetch ban info",
                    "status_code": 500
                }),
                mimetype="application/json"
            )

    except Exception as e:
        return Response(
            json.dumps({
                "error": str(e),
                "status_code": 500
            }),
            mimetype="application/json"
        )


@app.route("/bancheck", methods=["GET"])
def bancheck():

    api_key = request.args.get("key", "")
    player_id = request.args.get("uid", "")

    key_validation = validate_api_key(api_key)

    if "error" in key_validation:
        return Response(
            json.dumps(key_validation),
            mimetype="application/json"
        )

    if not player_id:
        return Response(
            json.dumps({
                "error": "Player ID is required",
                "status_code": 400
            }),
            mimetype="application/json"
        )

    return check_banned(player_id)


@app.route("/check_key", methods=["GET"])
def check_key():

    api_key = request.args.get("key", "")

    key_validation = validate_api_key(api_key)

    if "error" in key_validation:
        return Response(
            json.dumps(key_validation),
            mimetype="application/json"
        )

    return Response(
        json.dumps({
            "status": "valid",
            "key_status": VALID_API_KEYS.get(api_key)
        }),
        mimetype="application/json"
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081, debug=True)