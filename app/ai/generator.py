import os
import time
import logging
from openai import OpenAI
from app.db.database import get_leads

logger = logging.getLogger(__name__)

# Client is initialised lazily inside functions — key check moved out of import scope
# to prevent hard crash before main.py can catch it
client = None

def _get_client() -> OpenAI:
    """Returns an initialised OpenAI client, validating the key at call time."""
    global client
    if client is not None:
        return client
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("OPENAI_API_KEY not found in environment variables. Please update your .env file.")
    client = OpenAI(api_key=api_key)
    return client

def generate_personalized_email(lead: dict) -> dict:
    """
    Generates a personalized email for a single lead using OpenAI.
    """
    name = lead.get("name")
    niche = lead.get("niche")
    location = lead.get("location")
    website = lead.get("website")
    
    # Determine the specific observation
    has_website = website and website.lower() not in ["n/a", "", "none"]
    observation = "no website yet" if not has_website else "weak online presence"
    
    prompt = f"""
    You are a B2B outreach expert helping small businesses improve their online presence.
    
    Task: Write a short personalized email based on this business data:
    - Business Name: {name}
    - Niche: {niche}
    - Location: {location}
    - Observation: {observation}
    
    Constraints:
    - Under 120 words.
    - Sound natural and human, not like a template.
    - Mention the observation naturally.
    - Avoid spammy words or excessive hype.
    - End with a soft call to action.
    - No generic phrases like 'hope this finds you well'.
    
    Output Format:
    Subject: [Subject Line]
    Message: [Email Body]
    """
    
    max_retries = 3
    retry_delay = 2 # seconds
    
    for attempt in range(max_retries):
        try:
            ai_client = _get_client()
            response = ai_client.chat.completions.create(
                model="gpt-4o-mini", # Using a cost-effective but powerful model
                messages=[
                    {"role": "system", "content": "You are a professional B2B outreach expert."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            
            content = response.choices[0].message.content
            
            # Simple parsing for subject and message
            # Assuming AI follows "Subject: ..." and "Message: ..." format
            lines = content.strip().split("\n")
            subject = ""
            message_lines = []
            
            for line in lines:
                if line.lower().startswith("subject:"):
                    subject = line[8:].strip()
                elif line.lower().startswith("message:"):
                    # Start collecting message
                    continue
                elif subject: # Once we have a subject, everything after "Message:" is the message
                    message_lines.append(line)
            
            # Fallback if parsing fails slightly
            if not subject and lines:
                subject = f"Question for {name}"
                message = content
            else:
                message = "\n".join(message_lines).strip()
                
            return {
                "lead_id": lead.get("id"),
                "subject": subject,
                "message": message
            }
            
        except Exception as e:
            logger.error(f"Error generating email for lead {name} (Attempt {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                retry_delay *= 2
            else:
                return None

def generate_emails() -> list:
    """
    Fetches leads with status 'ready' and generates personalized emails for them.
    """
    # Only fetch leads that are scored and ready
    leads = get_leads(limit=10, status="ready")
    
    if not leads:
        logger.info("No 'ready' leads found in database.")
        return []
    
    generated_emails = []
    logger.info(f"Generating emails for {len(leads)} leads...")
    
    for lead in leads:
        email_data = generate_personalized_email(lead)
        if email_data:
            generated_emails.append(email_data)
            logger.info(f"Generated email for: {lead.get('name')}")
            
    return generated_emails

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # Test block
    # Note: Requires OPENAI_API_KEY in .env to work
    if not os.getenv("OPENAI_API_KEY"):
        logger.error("Error: OPENAI_API_KEY not found in .env file.")
    else:
        results = generate_emails()
        logger.info("\n--- Generated Emails ---")
        for email in results:
            logger.info(f"Lead ID: {email['lead_id']}")
            logger.info(f"Subject: {email['subject']}")
            logger.info(f"Message:\n{email['message']}")
            logger.info("-" * 30)
