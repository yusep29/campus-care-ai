from utils.json_storage import read_json

def retrieve_knowledge(question, top_k=3):
    """Retrieval ringan berbasis TF-IDF; cocok untuk demo, bukan RAG production."""
    docs = read_json("knowledge_base.json")
    if not docs:
        return []
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        corpus = [f'{d["topic"]} {d["question"]} {d["answer"]}' for d in docs]
        matrix = TfidfVectorizer().fit_transform(corpus + [question])
        scores = cosine_similarity(matrix[-1], matrix[:-1]).flatten()
        ranked = sorted(zip(scores, docs), key=lambda x: x[0], reverse=True)
        return [doc for score, doc in ranked[:top_k] if score > 0]
    except Exception:
        q = set(question.lower().split())
        ranked = []
        for doc in docs:
            words = set((doc["topic"] + " " + doc["question"] + " " + doc["answer"]).lower().split())
            ranked.append((len(q & words), doc))
        return [d for score, d in sorted(ranked, key=lambda x: x[0], reverse=True)[:top_k] if score]
