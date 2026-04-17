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


# 🔥 Main retrieval
def retrieve(query):
    event_id = extract_event_id(query)

    # 🔥 Event-specific retrieval (BEST PATH)
    if event_id:
        sql = f"""
        SELECT * FROM event_details
        WHERE event_id = '{event_id}'
        """

        with engine.connect() as conn:
            df = pd.read_sql(text(sql), conn)

        if df.empty:
            return ["❌ No data found for this event."]

        docs = df.apply(lambda r: f"""
Event ID: {safe(r.get('event_id'))}
Category: {safe(r.get('category_name'))}
Location: {safe(r.get('location'))}
Priority: {safe(r.get('priority'))}
Severity: {safe(r.get('severity'))}
Status: {safe(r.get('event_status'))}

Details:
{safe(r.get('additional_details'))}
""", axis=1).tolist()

        return docs

    # 🔥 Fallback (non-event queries)
    sql = """
    SELECT * FROM event_details
    LIMIT 5
    """

    with engine.connect() as conn:
        df = pd.read_sql(text(sql), conn)

    if df.empty:
        return ["No data available in database."]

    docs = df.apply(lambda r: f"""
Event ID: {safe(r.get('event_id'))}
Category: {safe(r.get('category_name'))}
Location: {safe(r.get('location'))}
Priority: {safe(r.get('priority'))}
Status: {safe(r.get('event_status'))}
""", axis=1).tolist()

    return docs