from fastapi import FastAPI
from pydantic import BaseModel

from retrieval.query_router import route_query
from retrieval.sql_handler import handle_sql_count, handle_sql_time, handle_sql_analytics
from rag.rag_pipeline import generate_answer

app = FastAPI()

class Query(BaseModel):
    query: str


@app.post("/ask")
def ask(q: Query):
    route = route_query(q.query)

    if route == "sql_count":
        return {"response": handle_sql_count(q.query)}

    if route == "sql_list":
        return {"response": handle_sql_list(q.query)}
    if route == "sql_time":
        return {"response": handle_sql_time(q.query)}
    if route == "sql_analytics":
        return {"response": handle_sql_analytics(q.query)}
    

    return {"response": generate_answer(q.query)}