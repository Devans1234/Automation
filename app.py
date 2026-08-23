import os
import requests
from flask import Flask, request

app = Flask(__name__)

# Loaded securely from Render's dashboard environment settings
ACCESS_TOKEN = os.environ.get("INSTAGRAM_PAGE_ACCESS_TOKEN")
VERIFY_TOKEN = os.environ.get("META_WEBHOOK_VERIFY_TOKEN")
BOT_USER_ID = os.environ.get("YOUR_INSTAGRAM_USER_ID")

@app.route("/webhook", methods=["GET", "POST"])
def webhook():
    # Meta Webhook Setup Verification Check
    if request.method == "GET":
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")

        if mode == "subscribe" and token == VERIFY_TOKEN:
            return challenge, 200
        return "Verification token mismatch", 403

    # Processing Live Instagram Comments
    if request.method == "POST":
        data = request.json
        
        try:
            for entry in data.get("entry", []):
                for change in entry.get("changes", []):
                    if change.get("field") == "comments":
                        comment_data = change.get("value", {})
                        comment_id = comment_data.get("id")
                        comment_text = comment_data.get("text", "")
                        sender_id = comment_data.get("from", {}).get("id")
                        
                        # Prevents the bot from replying to its own replies
                        if sender_id != BOT_USER_ID:
                            execute_reply(comment_id, comment_text)
                            
        except Exception as e:
            print(f"Error reading incoming payload: {e}")
            
        return "SUCCESS", 200

def execute_reply(comment_id, user_text):
    """Sends a public reply to the specific comment ID."""
    url = f"https://facebook.com{comment_id}/replies"
    
    # Custom keyword logic: Adjust these phrases to your liking!
    cleaned_text = user_text.lower()
    if "price" in cleaned_text or "cost" in cleaned_text:
        reply_message = "Sent you a DM with our pricing details! 📥"
    elif "link" in cleaned_text or "info" in cleaned_text:
        reply_message = "Check your DMs! The direct link is waiting for you. 🚀"
    else:
        reply_message = "Thanks for dropping by! Check your DMs for a special bonus. ✨"
        
    payload = {
        "message": reply_message,
        "access_token": ACCESS_TOKEN
    }
    
    response = requests.post(url, json=payload)
    return response.json()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
