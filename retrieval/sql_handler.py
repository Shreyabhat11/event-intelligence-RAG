import pandas as pd
import re
from sqlalchemy import create_engine, text
from config import DB_URL

engine = create_engine(DB_URL)


# 🔍 Extract event ID
def extract_event_id(query):
    match = re.search(r"(INC\d+)", query.upper())
    return match.group(1) if match else None


# 🛡️ Safe value handler
def safe(val):
    if val is None or str(val).strip() == "" or str(val).lower() == "nan":
        return "Not Available"
    return str(val)


# 📌 Event details
def handle_sql_event(query):
    event_id = extract_event_id(query)

    if not event_id:
        return "❌ Event ID not found in query."

    sql = text("""
    SELECT * FROM event_details
    WHERE event_id = :event_id
    """)

    with engine.connect() as conn:
        df = pd.read_sql(sql, conn, params={"event_id": event_id})

    if df.empty:
        return f"❌ Event {event_id} not found."

    r = df.iloc[0]

    return f"""
🚨 Event Details

Event ID: {safe(r.get('event_id'))}
Alarm ID: {safe(r.get('alarm_id'))}
Priority: {safe(r.get('priority'))}
Component ID: {safe(r.get('component_id'))}

 Location: {safe(r.get('location'))}
 Category: {safe(r.get('category_name'))}

 Severity: {safe(r.get('severity'))}
 Urgency: {safe(r.get('urgency'))}

 Generated Time: {safe(r.get('alarm_generated_time'))}
 Created Time: {safe(r.get('event_created_time'))}

 Agency: {safe(r.get('secondary_agency'))}
 Status: {safe(r.get('event_status'))}

 SOP Name: {safe(r.get('sop_name'))}
 SOP Description: {safe(r.get('sop_description'))}

 Additional Details:
{safe(r.get('additional_details'))}

 Coordinates: ({safe(r.get('latitude'))}, {safe(r.get('longitude'))})
"""


# 📊 Count queries
def handle_sql_count(query):
    q = query.lower()

    sql = "SELECT COUNT(*) FROM event_details WHERE 1=1"

    if "water" in q or "leak" in q:
        sql += " AND category_name ILIKE '%leak%'"

    if "pending" in q:
        sql += " AND (event_status ILIKE '%progress%' OR event_status ILIKE '%open%')"

    with engine.connect() as conn:
        result = pd.read_sql(text(sql), conn)

    return f"📊 Total events: {result.iloc[0, 0]}"


# 📅 Time-based queries
def handle_sql_time(query):
    sql = text("""
    SELECT * FROM event_details
    WHERE alarm_generated_time >= NOW() - INTERVAL '7 days'
    ORDER BY alarm_generated_time DESC
    LIMIT 5
    """)

    with engine.connect() as conn:
        df = pd.read_sql(sql, conn)

    if df.empty:
        return "No recent events found."

    docs = df.apply(lambda r: f"""
Event ID: {safe(r.get('event_id'))}
Priority: {safe(r.get('priority'))}
Location: {safe(r.get('location'))}
Status: {safe(r.get('event_status'))}
🕒 Time: {safe(r.get('alarm_generated_time'))}
""", axis=1).tolist()

    return "\n".join(docs)


# 📊 Analytics queries
def handle_sql_analytics(query):
    q = query.lower()

    # 🔥 Most common event
    if "most common" in q:
        sql = text("""
        SELECT category_name, COUNT(*) as count
        FROM event_details
        GROUP BY category_name
        ORDER BY count DESC
        LIMIT 1
        """)

        with engine.connect() as conn:
            df = pd.read_sql(sql, conn)

        if df.empty:
            return "No data available."

        return f"📊 Most common event: {safe(df.iloc[0]['category_name'])} ({df.iloc[0]['count']} times)"

    # 🔥 Latest priority (High / Low)
    if "latest" in q:
        if "high" in q:
            sql = text("""
            SELECT * FROM event_details
            WHERE priority IN ('High', 'Critical')
            ORDER BY alarm_generated_time DESC
            LIMIT 1
            """)
            label = "High"

        elif "low" in q:
            sql = text("""
            SELECT * FROM event_details
            WHERE priority ILIKE '%low%'
            ORDER BY alarm_generated_time DESC
            LIMIT 1
            """)
            label = "Low"

        else:
            return "Please specify priority (high/low)."

        with engine.connect() as conn:
            df = pd.read_sql(sql, conn)

        if df.empty:
            return f"No {label.lower()} priority events found."

        r = df.iloc[0]

        return f"""
🚨 Latest {label} Priority Alarm

Event ID: {safe(r.get('event_id'))}
Alarm ID: {safe(r.get('alarm_id'))}
Priority: {safe(r.get('priority'))}
 Location: {safe(r.get('location'))}
 Category: {safe(r.get('category_name'))}

 Status: {safe(r.get('event_status'))}
 Generated Time: {safe(r.get('alarm_generated_time'))}
"""

    return "Query not supported."