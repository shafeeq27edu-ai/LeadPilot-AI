# Walkthrough - Database Layer (LeadPilot)

The database layer provides a lightweight, persistence mechanism for business leads using SQLite. It is designed to be plug-and-play with the LeadPilot scraping modules.

## Setup

The module handles its own initialization. Simply importing the database module will ensure the database file and tables are created.

- **DB File**: `data/leadpilot.db`
- **Module**: `app/db/database.py`

## Core Functions

### 1. Inserting Data
You can insert single leads or lists of leads. The system automatically prevents duplicates if the Name + Phone or Name + Address already exists.

```python
from app.db.database import insert_lead, insert_many

lead_data = {
    "name": "Coffee House",
    "address": "Indiranagar, Bangalore",
    "phone": "9876543210",
    "website": "http://coffee.com",
    "niche": "cafe",
    "location": "Bangalore"
}

insert_lead(lead_data)
```

### 2. Fetching Data
Leads are returned as structured Python dictionaries, making them easy to use in APIs or AI processing scripts.

```python
from app.db.database import get_leads

leads = get_leads(limit=20)
for lead in leads:
    print(lead["name"], lead["status"])
```

### 3. Updating Status
Manage the lead lifecycle by updating the `status` field (e.g., 'new', 'contacted', 'closed').

```python
from app.db.database import update_status

update_status(lead_id=1, status="contacted")
```

## Migration Readiness
The module uses standard SQL and clean parameterization. If you decide to migrate to PostgreSQL or Supabase:
1. Update the `DB_PATH` and connection logic in `app/db/database.py`.
2. The function signatures and return types will remain the same, ensuring the rest of the application doesn't break.
