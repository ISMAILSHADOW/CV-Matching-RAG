import os
import json
import chromadb
from chromadb.utils import embedding_functions

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from app.rag import normalize_arabic

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data", "vector_db"))
DATASET_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "data", "eval_dataset.json"))

client = chromadb.PersistentClient(path=DB_DIR)
emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="intfloat/multilingual-e5-base")
collection = client.get_collection(name="cv_collection", embedding_function=emb_fn) # type: ignore
def evaluate_retrieval(top_k: int = 4):
    with open(DATASET_PATH, 'r', encoding='utf-8') as f:
        dataset = json.load(f)

    total_queries = len(dataset)
    total_accuracy = 0.0
    total_mrr = 0.0

    for item in dataset:
        original_query = item["query"]
        expected_files = item["expected_source_files"]

        processed_query = "query: " + normalize_arabic(original_query)

        results = collection.query(
            query_texts=[processed_query],
            n_results=top_k
        )

        retrieved_metadatas = results["metadatas"][0] # type: ignore
        raw_retrieved_files = [meta.get("source_file") for meta in retrieved_metadatas]

        unique_retrieved_files = []
        for file in raw_retrieved_files:
            if file not in unique_retrieved_files:
                unique_retrieved_files.append(file)

        hits = 0
        first_relevant_rank = 0
        for rank, retrieved_file in enumerate(unique_retrieved_files, start=1):
            if retrieved_file in expected_files:
                hits += 1
                if first_relevant_rank == 0:
                    first_relevant_rank = rank

        max_hits = min(top_k, len(expected_files))
        accuracy = hits / max_hits
        mrr = (1.0 / first_relevant_rank) if first_relevant_rank > 0 else 0.0

        total_accuracy += accuracy
        total_mrr += mrr

    avg_acc = (total_accuracy / total_queries) * 100
    avg_mrr = total_mrr / total_queries

    print("RAG SYSTEM RETRIEVAL SCORE")
    print(f"Accuracy @top_k = {top_k}): {avg_acc:.2f}%")
    print(f"Mean Reciprocal Rank (MRR): {avg_mrr:.4f}")

if __name__ == "__main__":
    for i in range(1, 11):
        evaluate_retrieval(i)
