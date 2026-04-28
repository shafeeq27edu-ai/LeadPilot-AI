import os
import time
import requests
import logging
from app.db.database import get_lead_by_id, update_status

# Configuration — loaded lazily inside function to ensure .env is fully resolved
MAILGUN_API_KEY = os.getenv("MAILGUN_API_KEY")
MAILGUN_DOMAIN = os.getenv("MAILGUN_DOMAIN")
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
# NOTE: MAILGUN_URL is NOT built here — it's built inside send_emails() to avoid None domain

# Setup Logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/email.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def send_emails(generated_emails: list) -> None:
    """
    Sends personalized emails using the Mailgun API.
    """
    # Re-read env vars at call time to ensure .env is loaded
    api_key = os.getenv("MAILGUN_API_KEY")
    domain = os.getenv("MAILGUN_DOMAIN")
    sender = os.getenv("SENDER_EMAIL")
    mailgun_url = f"https://api.mailgun.net/v3/{domain}/messages"

    if not all([api_key, domain, sender]):
        print("Error: Mailgun configuration missing in .env")
        logging.error("Mailgun configuration missing in .env")
        return

    # Limit sending to 20 per run
    max_to_send = 20
    count = 0
    
    print(f"Processing {len(generated_emails)} potential emails...")
    
    for email_data in generated_emails:
        if count >= max_to_send:
            print("Reached maximum send limit for this run (20).")
            break
            
        lead_id = email_data.get("lead_id")
        subject = email_data.get("subject")
        message = email_data.get("message")
        
        # Fetch lead details from DB
        lead = get_lead_by_id(lead_id)
        if not lead:
            logging.warning(f"Lead ID {lead_id} not found in database. Skipping.")
            continue
            
        recipient_email = lead.get("email")
        lead_name = lead.get("name")
        
        # Validation: Skip if no email
        if not recipient_email or recipient_email.lower() in ["n/a", "", "none"]:
            msg = f"Skipped: Lead '{lead_name}' has no email address."
            print(msg)
            logging.info(msg)
            continue
            
        # Send via Mailgun API
        try:
            print(f"Sending email to {lead_name} ({recipient_email})...")
            
            response = requests.post(
                mailgun_url,
                auth=("api", api_key),
                data={
                    "from": sender,
                    "to": recipient_email,
                    "subject": subject,
                    "text": message
                },
                timeout=10
            )
            
            if response.status_code == 200:
                msg = f"✅ Success: Email sent to {lead_name} ({recipient_email})"
                print(msg)
                logging.info(msg)
                
                # Update status in DB
                update_status(lead_id, "contacted")
                count += 1
                
                # Rate limiting delay
                time.sleep(2) 
            else:
                msg = f"❌ Failure: Mailgun returned {response.status_code} for {lead_name}. Error: {response.text}"
                print(msg)
                logging.error(msg)
                
        except Exception as e:
            msg = f"❌ Exception: Error sending to {lead_name}: {e}"
            print(msg)
            logging.error(msg)
            
    print(f"\nOutreach complete. Total sent: {count}")

if __name__ == "__main__":
    # Test block logic
    # Note: Requires Mailgun credentials in .env to function
    from app.ai.generator import generate_emails
    
    print("Fetching 'ready' leads and generating messages...")
    emails = generate_emails()
    
    if emails:
        send_emails(emails)
    else:
        print("No emails to send.")
