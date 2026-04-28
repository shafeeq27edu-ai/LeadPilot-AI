# Implementation Plan - Lead Scoring Engine (LeadPilot)

## 1. Module Structure
- File: `app/scoring/lead_score.py`
- Dependencies: `app/db/database.py`

## 2. Scoring Algorithm
The scoring engine calculates a numerical score (0-100) based on the presence or absence of key business data:

- **Website Check**:
    - Missing Website: **+50** (High potential for service offering)
    - Website Exists: **+0**
- **Phone Check**:
    - Has Phone: **+10** (Easier to contact)
    - Missing Phone: **-10**
- **Address Check**:
    - Missing Address: **-5** (Slight penalty for lower physical credibility)
- **Metadata Logic**:
    - Website present but suspicious (Placeholder logic): **+10**

## 3. Classification Rules
After calculation, each lead is assigned a priority:
- **HIGH**: Score >= 60
- **MEDIUM**: Score 30-59
- **LOW**: Score < 30

## 4. Pipeline Integration
1. **Fetch**: Retrieve all leads with status 'new' (or all leads) from the database.
2. **Score**: Apply the logic to each lead.
3. **Update**: 
    - Write the calculated `score` back to the database.
    - Update `status` to "ready" for **HIGH** priority leads.
    - Update `status` to "pending" for others.

## 5. Output Format
Returns a list of dictionaries with:
- `id`: Lead ID
- `score`: Numerical score
- `priority`: Text label (HIGH, MEDIUM, LOW)
