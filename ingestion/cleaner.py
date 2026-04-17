import pandas as pd

df = pd.read_csv("data/V_EVENT_DETAILS_202512311554.csv", low_memory=False, on_bad_lines='skip')

# Normalize columns
df.columns = df.columns.str.strip().str.upper().str.replace(" ", "_")

# Keep only required columns
cols = [
    "ALARM_ID","EVENT_ID","PRIORITY","COMPONENT_ID",
    "SEVERITY","URGENCY","ALARM_GENERATED_TIME",
    "EVENT_CREATED_TIME","LOCATION","CATEGORY_NAME",
    "SOP_NAME","SOP_DESCRIPTION","SOP_DOCUMENT_URL",  # 👈 ADD BACK
    "SECONDARY_AGENCY","EVENT_STATUS",
    "ADDITIONAL_DETAILS","LATITUDE","LONGITUDE"
]

df = df[[c for c in cols if c in df.columns]]

# Fix timestamps
df["ALARM_GENERATED_TIME"] = pd.to_datetime(df["ALARM_GENERATED_TIME"], errors='coerce')
df["EVENT_CREATED_TIME"] = pd.to_datetime(df["EVENT_CREATED_TIME"], errors='coerce')

# Fill missing text

for col in ["SOP_NAME", "SOP_DESCRIPTION"]:
    if col in df.columns:
        df[col] = df[col].fillna("No SOP available")
    else:
        df[col] = "No SOP available"
        
for col in ["LOCATION","CATEGORY_NAME","ADDITIONAL_DETAILS"]:
    if col in df.columns:
        df[col] = df[col].fillna("Not Available")

df.columns = [c.lower() for c in df.columns]

df.to_csv("data/cleaned_events.csv", index=False)

print("✅ Cleaned CSV ready")