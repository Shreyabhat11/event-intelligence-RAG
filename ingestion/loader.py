import pandas as pd
from sqlalchemy import create_engine
from config import DB_URL

engine = create_engine(DB_URL)

df = pd.read_csv("data/cleaned_events.csv")

# Normalize column names
df.columns = df.columns.str.lower()

# Replace NaN
df = df.fillna("Not Available")

# Push to DB
df.to_sql("event_details", engine, if_exists="replace", index=False)

print("✅ Data loaded successfully")