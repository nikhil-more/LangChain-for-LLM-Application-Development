from flask import Flask, request, jsonify
import json

app = Flask(__name__)

def load_rules():
    with open("rules.json") as f:
        data = json.load(f)
    return data.get("whitelist", []), data.get("blocklist", [])

@app.route("/receive_url", methods=["POST"])
def receive_url():
    data = request.get_json()
    url = data.get("url", "")
    tab_id = data.get("tabId")
    print(f"[+] Received URL from Tab {tab_id}: {url}")

    whitelist, blocklist = load_rules()

    # Block if in blocklist
    if any(domain in url for domain in blocklist):
        print(f"[-] URL is blocked: {url}")
        return jsonify({"close_tab": True})

    return jsonify({"close_tab": False})

    # # Allow if in whitelist
    # if any(domain in url for domain in whitelist):
    #     print(f"[✓] URL is allowed: {url}")
    #     return jsonify({"close_tab": False})

    # # Default: block
    # print(f"[!] URL is unlisted, defaulting to block: {url}")
    # return jsonify({"close_tab": True})

if __name__ == "__main__":
    app.run(port=5000)
