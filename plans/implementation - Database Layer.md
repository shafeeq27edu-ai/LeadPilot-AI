# Implementation Plan - Database Layer (LeadPilot)

## 1. Module Structure
- File: `app/db/database.py`
- Database: `data/leadpilot.db` (SQLite)

## 2. Schema Design
Table: `leads`
- `id`: INTEGER PRIMARY KEY AUTOINCREMENT
- `user_id`: TEXT (for multi-tenant support)
- `name`: TEXT
- `address`: TEXT
- `phone`: TEXT
- `website`: TEXT
- `niche`: TEXT
- `location`: TEXT
- `score`: INTEGER (default 0)
- `status`: TEXT (default 'new')
- `created_at`: TIMESTAMP (default CURRENT_TIMESTAMP)

## 3. Core Functions
- **`init_db()`**: Checks if the database/table exists and creates it if not.
- **`insert_lead(lead)`**: Inserts a single lead with duplicate checking (Name + Phone or Name + Address).
- **`insert_many(leads)`**: Optimized bulk insertion.
- **`get_leads(limit)`**: Retrieves leads as structured Python dictionaries.
- **`update_status(lead_id, status)`**: Updates the status of a specific lead.

## 4. Design Principles
- **Parameterized Queries**: All queries use `?` placeholders to prevent SQL injection.
- **Connection Management**: Uses context managers or dedicated helper to ensure connections are closed.
- **Scalability**: Designed with clean SQL to allow future migration to PostgreSQL.
- **Error Handling**: Basic try-except blocks for database operations.

## 5. Output Format
- Functions return pure Python dictionaries/lists for easy consumption by the scraper or AI modules.
