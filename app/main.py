from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from app.models import QueryRequest, QueryResponse
from app.rag import execute_rag_pipeline
import os

app = FastAPI(title="CV RAG System API")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data", "raw"))

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    return FileResponse("app/templates/index.html") # type: ignore

@app.get("/download/{file_name}")
async def download_pdf(file_name: str):
    safe_file_name = os.path.basename(file_name)
    file_path = os.path.join(RAW_DATA_DIR, safe_file_name)
    
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="CV file not found.")
        
    return FileResponse(
        path=file_path, 
        filename=safe_file_name, 
        media_type='application/pdf'
    )

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    result_dict = execute_rag_pipeline(request.query, request.top_k, request.provider)
    
    return QueryResponse(
        answer=result_dict["answer"],
        sources=result_dict["sources"]
    )