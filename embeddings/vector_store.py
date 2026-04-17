import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer
from sqlalchemy import create_engine
from config import DB_URL, EMBEDDING_MODEL, COLLECTION_NAME

engine = create_engine(DB_URL)

df = pd.read_sql("SELECT * FROM event_details", engine)

model = SentenceTransformer(EMBEDDING_MODEL)

client = chromadb.Client()
collection = client.create_collection(name=COLLECTION_NAME)

# -------------------------------
# ✅ STEP 1: FEATURE ENGINEERING
# -------------------------------

def create_event_text(row):
    return f"""
Incident {row['event_id']} is a {row['category_name']} event.

Priority: {row['priority']}
Severity: {row['severity']}
Urgency: {row['urgency']}

Location: {row['location']}

Alarm generated at {row['alarm_generated_time']} 
from component {row['component_id']}

Status: {row['event_status']}

--- SOP INFORMATION ---
SOP Name: {row['sop_name']}
SOP Description: {row['sop_description']}

Additional Details: {row['additional_details']}
"""

# -------------------------------
# ✅ STEP 2: CHUNKING FUNCTION
# -------------------------------

def chunk_text(text, chunk_size=300, overlap=50):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap

    return chunks

# -------------------------------
# BUILD DOCUMENTS
# -------------------------------

documents = []
metadatas = []
ids = []

counter = 0

for _, row in df.iterrows():
    event_text = create_event_text(row)

    chunks = chunk_text(event_text)

    for chunk in chunks:
        documents.append(chunk)

        # ✅ Metadata per chunk
        metadatas.append({
            "alarm_id": str(row["alarm_id"]),
            "event_id": str(row["event_id"]),
            "priority": str(row["priority"]),
            "component_id": str(row["component_id"]),
            "severity": str(row["severity"]),
            "urgency": str(row["urgency"]),
            "month": str(pd.to_datetime(row["alarm_generated_time"]).month) if pd.notnull(row["alarm_generated_time"]) else "unknown"
        })

        ids.append(str(counter))
        counter += 1

# -------------------------------
# EMBEDDINGS
# -------------------------------

embeddings = model.encode(documents).tolist()

BATCH_SIZE = 1000  # safe size

for i in range(0, len(documents), BATCH_SIZE):
    collection.add(
        documents=documents[i:i+BATCH_SIZE],
        embeddings=embeddings[i:i+BATCH_SIZE],
        metadatas=metadatas[i:i+BATCH_SIZE],
        ids=ids[i:i+BATCH_SIZE]
    )

print("✅ Data inserted in batches")

print("✅ Feature engineering + chunking + embeddings DONE")