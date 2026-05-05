import os
import fitz
import chromadb
from chromadb.utils import embedding_functions
from camel_tools.utils.dediac import dediac_ar
from camel_tools.utils.normalize import (
    normalize_alef_ar,
    normalize_alef_maksura_ar,
    normalize_teh_marbuta_ar,
    normalize_unicode
)

RAW_DATA_DIR = "../data/raw"
DB_DIR = "../data/vector_db"

def extract_text_from_pdf(pdf_path):
    try:
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text("text") + "\n" # type: ignore
        return " ".join(text.split())
    except Exception as e:
        print(f"Failed to read {pdf_path}: {e}")
        return ""

def chunk_text(text: str, chunk_size=140, overlap=30):
    words = text.split()
    chunks = []
    step = chunk_size - overlap

    for i in range(0, len(words), step):
        chunk = words[i:i + chunk_size]
        chunks.append(" ".join(chunk))
        if i + chunk_size >= len(words):
            break
    return chunks

def normalize_arabic(text: str) -> str:
    if not text:
        return text
        
    text = dediac_ar(text)
    text = normalize_alef_ar(text)
    text = normalize_alef_maksura_ar(text)
    text = normalize_teh_marbuta_ar(text)
    text = normalize_unicode(text)
    
    return text

def build_vector_database():
    print("Initializing local ChromaDB...")
    client = chromadb.PersistentClient(path=DB_DIR)
    
    emb_fn = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="intfloat/multilingual-e5-base")
    
    try:
        client.delete_collection(name="cv_collection")
    except Exception: 
        pass
        
    collection = client.create_collection(name="cv_collection", embedding_function=emb_fn) # type: ignore

    pdf_files = [f for f in os.listdir(RAW_DATA_DIR) if f.endswith('.pdf')]
    print(f"Found {len(pdf_files)} PDFs. Starting processing...")

    total_chunks_added = 0

    for filename in pdf_files:
        file_path = os.path.join(RAW_DATA_DIR, filename)
        
        raw_text = extract_text_from_pdf(file_path)
        if not raw_text:
            continue
        normalized_text = normalize_arabic(raw_text)
        chunks = ["passage: " + chunk for chunk in chunk_text(normalized_text)]
        
        ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]
        metadatas = [{"source_file": filename, "chunk_index": i} for i in range(len(chunks))]
        
        collection.add(
            documents=chunks,
            metadatas=metadatas, # type: ignore
            ids=ids
        )
        total_chunks_added += len(chunks)
        print(f"Processed {filename}: Generated {len(chunks)} chunks.")

    print(f"\nPhase 1 Complete. {total_chunks_added} total chunks embedded and stored in {DB_DIR}.")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    build_vector_database()

