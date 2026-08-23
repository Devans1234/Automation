import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# Securely load your environment variables from Render
ACCESS_TOKEN = os.environ.get("INSTAGRAM_PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.environ.get("META_WEBHOOK_VERIFY_TOKEN")
# This is your Instagram Business Account ID
INSTAGRAM_ACCOUNT_ID = os.environ.get("YOUR_INSTAGRAM_ACCOUNT_ID")

# MAP: Link each Instagram Post (Media ID) to its specific Amazon link.
# Tip: Required Amazon disclosure included in each link.
PRODUCT_CATALOG = {
    "1234567890123456": "https://amzn.to #ad", 
    "9876543210987654": "https://amzn.to #ad",
}

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # 1. Meta Webhook Verification (GET request)
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Verification failed", 403

    # 2. Process Live Comments (POST request)
    if request.method == "POST":
        data = request.json
        try:
            for entry in data.get("entry",):
                for change in entry.get("changes",):
                    if change.get("field") == "comments":
                        val = change.get("value", {})
                        comment_id = val.get("id")
                        media_id = val.get("media", {}).get("id")
                        comment_text = val.get("text", "").lower()
                        
                        # Only reply if user asks for it (Keyword: "link" or "price")
                        if "link" in comment_text or "price" in comment_text:
                            send_private_reply(comment_id, media_id)
        except Exception as e:
            print(f"Error processing payload: {e}")
        return "EVENT_RECEIVED", 200

def send_private_reply(comment_id, media_id):
    """Sends a DM to the user using the Messages API."""
    amazon_link = PRODUCT_CATALOG.get(media_id, "Check our bio for all links! #ad")
    
    # Meta endpoint for private replies to comments
    url = f"https://facebook.com{INSTAGRAM_ACCOUNT_ID}/messages"
    
    payload = {
        "recipient": {"comment_id": comment_id},
        "message": {"text": f"Here is the link you requested: {amazon_link}"},
        "access_token": ACCESS_TOKEN
    }
    
    response = requests.post(url, json=payload)
    return response.json()

if __name__ == "__main__":
    # Render binds to the PORT environment variable dynamically
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
