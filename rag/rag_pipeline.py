# import requests
# from retrieval.hybrid_retriever import retrieve

# def generate_answer(query):
#     docs = retrieve(query)

#     if not docs:
#         return "No relevant data found."

#     context = "\n\n".join(docs)

#     prompt = f"""
# You are an AI assistant for operational event intelligence.

# Use ONLY the provided context to answer.

# If information is missing, say:
# "Insufficient data available."

# Context:
# {context}

# Question:
# {query}

# Answer:
# """

#     response = requests.post(
#         "http://localhost:11434/api/generate",
#         json={
#             "model": "llama3",
#             "prompt": prompt,
#             "stream": False
#         }
#     )

#     return response.json()["response"]

from retrieval.hybrid_retriever import retrieve

def generate_answer(query):
    docs = retrieve(query)
    context = "\n".join(docs)

    return context