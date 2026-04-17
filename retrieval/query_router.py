def route_query(query):
    q = query.lower()

    # Incident-specific queries
    if "inc" in q:
        if "sop" in q or "steps" in q or "actions" in q:
            return "rag_event"
        return "sql_event"

    # Count queries
    if "how many" in q or "count" in q:
        return "sql_count"

    # Time-based queries
    if "last week" in q or "today" in q or "between" in q:
        return "sql_time"

    # Listing queries
    if "list" in q or "show" in q:
        return "sql_list"

    if "latest" in q and ("high" in q or "low" in q):
        return "sql_analytics"

    return "rag"