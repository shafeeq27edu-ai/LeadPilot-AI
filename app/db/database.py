import sqlite3
import os

# Database Configuration — absolute path anchored to this file's location
# This ensures the DB is always found regardless of where the script is launched from
_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(_PROJECT_ROOT, "data", "leadpilot.db")

def init_db():
    """Initializes the database and creates the leads table if it doesn't exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                name TEXT,
                email TEXT,
                address TEXT,
                phone TEXT,
                website TEXT,
                niche TEXT,
                location TEXT,
                score INTEGER DEFAULT 0,
                status TEXT DEFAULT 'new',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        # Add a unique constraint to help with duplicate prevention
        # We can also handle this in Python logic as requested
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_status ON leads (status)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_name ON leads (name)')
        conn.commit()

def insert_lead(lead: dict) -> None:
    """
    Inserts a single lead into the database.
    Prevents duplicates based on (name + phone) or (name + address).
    """
    name = lead.get("name")
    phone = lead.get("phone")
    address = lead.get("address")
    
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Duplicate check logic
        query = "SELECT id FROM leads WHERE (name = ? AND phone = ?) OR (name = ? AND address = ?)"
        cursor.execute(query, (name, phone, name, address))
        
        if cursor.fetchone():
            # print(f"Duplicate lead found: {name}. Skipping...")
            return

        # Insert logic
        insert_query = '''
            INSERT INTO leads (user_id, name, email, address, phone, website, niche, location, score, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        cursor.execute(insert_query, (
            lead.get("user_id"),
            name,
            lead.get("email"),
            address,
            phone,
            lead.get("website"),
            lead.get("niche"),
            lead.get("location"),
            lead.get("score", 0),
            lead.get("status", "new")
        ))
        conn.commit()

def insert_many(leads: list) -> None:
    """Inserts multiple leads into the database efficiently using executemany."""
    if not leads:
        return

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Pre-fetch existing names to filter duplicates efficiently
        names = list(set([l.get("name") for l in leads if l.get("name")]))
        existing_set = set()
        
        if names:
            placeholders = ','.join(['?'] * len(names))
            cursor.execute(f"SELECT name, phone, address FROM leads WHERE name IN ({placeholders})", names)
            for r in cursor.fetchall():
                existing_set.add((r[0], r[1])) # name, phone
                existing_set.add((r[0], r[2])) # name, address
                
        to_insert = []
        for lead in leads:
            name = lead.get("name")
            phone = lead.get("phone")
            address = lead.get("address")
            
            if (name, phone) in existing_set or (name, address) in existing_set:
                continue
                
            to_insert.append((
                lead.get("user_id"),
                name,
                lead.get("email"),
                address,
                phone,
                lead.get("website"),
                lead.get("niche"),
                lead.get("location"),
                lead.get("score", 0),
                lead.get("status", "new")
            ))
            
            # Prevent duplicates within the batch
            existing_set.add((name, phone))
            existing_set.add((name, address))
            
        if to_insert:
            insert_query = '''
                INSERT INTO leads (user_id, name, email, address, phone, website, niche, location, score, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            cursor.executemany(insert_query, to_insert)
            conn.commit()

def get_leads(limit: int = 50, status: str = None) -> list:
    """Fetches leads from the database and returns them as a list of dictionaries."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if status:
            cursor.execute("SELECT * FROM leads WHERE status = ? ORDER BY created_at DESC LIMIT ?", (status, limit))
        else:
            cursor.execute("SELECT * FROM leads ORDER BY created_at DESC LIMIT ?", (limit,))
        
        # Convert sqlite3.Row objects to dictionaries
        return [dict(row) for row in cursor.fetchall()]

def update_status(lead_id: int, status: str) -> None:
    """Updates the status of a specific lead."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE leads SET status = ? WHERE id = ?", (status, lead_id))
        conn.commit()

def update_lead_score(lead_id: int, score: int) -> None:
    """Updates the score of a specific lead."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE leads SET score = ? WHERE id = ?", (score, lead_id))
        conn.commit()

def get_lead_by_id(lead_id: int) -> dict:
    """Fetches a single lead by its ID."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

def get_leads_without_email(limit: int = 100) -> list:
    """
    Fetches leads that have a real website but no email address yet.
    These are the candidates for the Email Finder to process.
    """
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM leads
            WHERE (email IS NULL OR email = '' OR email = 'N/A')
            AND website IS NOT NULL
            AND website != ''
            AND website != 'N/A'
            ORDER BY score DESC
            LIMIT ?
        """, (limit,))
        return [dict(row) for row in cursor.fetchall()]

def update_lead_email(lead_id: int, email: str) -> None:
    """Updates the email address of a specific lead."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE leads SET email = ? WHERE id = ?", (email, lead_id))
        conn.commit()

# Ensure database is initialized when module is imported
init_db()

if __name__ == "__main__":
    # Test block
    sample = {
        "user_id": "test_user_123",
        "name": "Test Restaurant",
        "address": "Bangalore Main St",
        "phone": "1234567890",
        "website": "https://test.com",
        "niche": "restaurant",
        "location": "bangalore"
    }

    print("Inserting sample lead...")
    insert_lead(sample)
    
    print("Fetching leads...")
    leads = get_leads(10)
    for l in leads:
        print(l)
    
    if leads:
        print(f"Updating status for lead ID: {leads[0]['id']}...")
        update_status(leads[0]['id'], "contacted")
        print("Updated leads:", get_leads(1))
