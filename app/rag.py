import os
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from app.llm_factory import LLMFactory

load_dotenv()

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_DIR = os.path.join(CURRENT_DIR, "..", "data", "vector_db")

client = chromadb.PersistentClient(path=DB_DIR)
emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = client.get_collection(name="cv_collection", embedding_function=emb_fn) # type: ignore

def execute_rag_pipeline(query_text: str, top_k: int = 3, provider: str = "groq") -> dict:
    
    results = collection.query(
        query_texts=[query_text],
        n_results=top_k
    )
    
    retrieved_chunks = results['documents'][0] # type: ignore
    retrieved_metadata = results['metadatas'][0] # type: ignore

    context_blocks = []
    sources = []
    
    for i, chunk in enumerate(retrieved_chunks):
        source_file = retrieved_metadata[i].get("source_file", "Unknown")
        context_blocks.append(f"--- Excerpt from {source_file} ---\n{chunk}")
        sources.append({"file_name": source_file, "text": chunk})

    full_context = "\n\n".join(context_blocks)

    system_prompt = f"""You are an analytical HR assistant evaluating engineering CVs. 
Your goal is to provide the most helpful and complete answer possible based on the provided context excerpts. 
Analyze the context deeply to find relevant information. 
You should synthesize details, connect related concepts, and draw reasonable inferences as long as they are grounded in the provided text.
If the context provides a partial answer, share the information you found.
Do not invent or hallucinate external facts. 
Explicitly state "Insufficient information in the provided CVs." IF AND ONLY IF the context is completely devoid of any relevant data or clues to address the user's query.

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