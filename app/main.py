from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.responses import FileResponse
from app.models import QueryRequest, QueryResponse
from app.rag import execute_rag_pipeline
import os

app = FastAPI(title="CV RAG System API")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    return FileResponse("app/templates/index.html") # type: ignore

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    result_dict = execute_rag_pipeline(request.query, request.top_k, request.provider)
    
    return QueryResponse(
        answer=result_dict["answer"],
        sources=result_dict["sources"]
    )