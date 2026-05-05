import os
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from app.llm_factory import LLMFactory
from camel_tools.utils.dediac import dediac_ar
from camel_tools.utils.normalize import (
    normalize_alef_ar,
    normalize_alef_maksura_ar,
    normalize_teh_marbuta_ar,
    normalize_unicode
)

load_dotenv()

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(CURRENT_DIR, "..", "data", "vector_db")

client = chromadb.PersistentClient(path=DB_DIR)
emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="intfloat/multilingual-e5-base")
collection = client.get_collection(name="cv_collection", embedding_function=emb_fn) # type: ignore


def normalize_arabic(text: str) -> str:
    if not text:
        return text
        
    text = dediac_ar(text)
    text = normalize_alef_ar(text)
    text = normalize_alef_maksura_ar(text)
    text = normalize_teh_marbuta_ar(text)
    text = normalize_unicode(text)
    
    return text

def execute_rag_pipeline(query_text: str, top_k: int = 3, provider: str = "groq") -> dict:
    query_text = "query: " + normalize_arabic(query_text)
    results = collection.query(
        query_texts=[query_text],
        n_results=top_k
    )

    documents = results["documents"][0] # type: ignore
    metadatas = results["metadatas"][0] # type: ignore
    distances = results.get("distances", [None])[0] if results.get("distances") else None # type: ignore
    filtered_docs = []
    filtered_meta = []

    threshold = 0.8  

    for i, doc in enumerate(documents):
        if distances:
            if distances[i] > threshold:
                continue

        filtered_docs.append(doc)
        filtered_meta.append(metadatas[i])
    
    retrieved_chunks = filtered_docs
    retrieved_metadata = filtered_meta

    context_blocks = []
    sources = []

    seen_texts = set()

    for i, chunk in enumerate(retrieved_chunks):
        meta = retrieved_metadata[i]

        source_file = meta.get("source_file", "Unknown")
        chunk_text = chunk.strip()

        if chunk_text.startswith("passage: "):
            chunk_text = chunk_text[9:]

        if chunk_text in seen_texts:
            continue

        seen_texts.add(chunk_text)

        context_blocks.append(
             f"""
========================
CV FILE: {source_file}
========================
{chunk_text}
"""
    )

        sources.append({
            "file_name": source_file,
            "text": chunk_text
        })

    full_context = "\n\n".join(context_blocks)

    system_prompt = f"""You are an analytical HR assistant evaluating engineering CVs.
Your goal is to provide the most helpful and complete answer possible based on the provided context excerpts.
Analyze the context deeply to find relevant information.
You should synthesize details, connect related concepts, and draw reasonable inferences as long as they are grounded in the provided text.
If the context provides a partial answer, share the information you found.
Do not invent or hallucinate external facts.
Explicitly state "Insufficient information in the provided CVs." IF AND ONLY IF the context is completely devoid of any relevant data or clues to address the user's query.

IMPORTANT: Respond in the same language as the user's query (e.g., if the user asks in Arabic, answer in Arabic).

CONTEXT:
{full_context}

ADDITIONAL NOTES:
Format your response using Markdown. Use **bolding** for candidate names or key technologies, and use bullet points when listing multiple candidates or skills.

USER QUESTION:
{query_text}
"""

    llm_answer = LLMFactory.generate(prompt=system_prompt, provider=provider)

    return {
        "answer": llm_answer,
        "sources": sources
    }