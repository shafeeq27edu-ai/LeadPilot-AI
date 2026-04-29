import logging
from app.db.database import get_leads, update_status, update_lead_score

logger = logging.getLogger(__name__)

def calculate_score(lead: dict) -> int:
    """
    Calculates a score for a single lead based on business data.
    """
    score = 0
    
    # 1. Website Scoring
    website = lead.get("website")
    if not website or website.lower() in ["n/a", "", "none"]:
        score += 50
    else:
        # Website exists, check if it's suspicious (e.g., placeholder or very short)
        # For now, we add +0 for normal website, but placeholder for suspicious +10
        if len(website) < 10: # Simple heuristic placeholder
            score += 10
        else:
            score += 0
            
    # 2. Phone Scoring
    phone = lead.get("phone")
    if phone and phone.lower() not in ["n/a", "", "none"]:
        score += 10
    else:
        score -= 10
        
    # 3. Address Scoring
    address = lead.get("address")
    if not address or address.lower() in ["n/a", "", "none"]:
        score -= 5
        
    return score

def get_priority(score: int) -> str:
    """Classifies the priority based on the score."""
    if score >= 60:
        return "HIGH"
    elif score >= 30:
        return "MEDIUM"
    else:
        return "LOW"

def score_leads() -> list:
    """
    Fetches all leads, calculates scores, updates the database, and returns results.
    """
    # CRITICAL FIX: Only score 'new' leads
    # Scoring ALL leads would reset 'contacted' leads back to 'ready',
    # causing duplicate emails and domain reputation damage.
    leads = get_leads(limit=100, status="new")
    scored_results = []
    
    for lead in leads:
        lead_id = lead.get("id")
        score = calculate_score(lead)
        priority = get_priority(score)
        
        # Determine status update
        new_status = "ready" if priority == "HIGH" else "pending"
        
        # Update Database
        update_lead_score(lead_id, score)
        update_status(lead_id, new_status)
        
        scored_results.append({
            "id": lead_id,
            "name": lead.get("name"),
            "score": score,
            "priority": priority,
            "status": new_status
        })
        
    return scored_results

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    # Test block
    logger.info("Starting lead scoring process...")
    results = score_leads()
    
    if not results:
        logger.info("No leads found in database to score.")
    else:
        logger.info(f"Scored {len(results)} leads.")
        for r in results[:10]: # Print first 10 for brevity
            logger.info(f"ID: {r['id']} | Name: {r['name']} | Score: {r['score']} | Priority: {r['priority']}")
