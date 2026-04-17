from sqlalchemy import create_engine, text

DB_URL = "postgresql://postgres:Sneakers&2Ts@localhost:5432/event_rag"

try:
    engine = create_engine(DB_URL)

    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print("✅ DB Connected Successfully:", result.scalar())

except Exception as e:
    print("❌ DB Connection Failed:", str(e))