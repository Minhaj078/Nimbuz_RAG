
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.hr_assistant.ingest_to_db import main as ingest_policies
import json

from fastapi.responses import StreamingResponse
from src.hr_assistant.assistant import build_agent

from pydantic import BaseModel, Field
from src.hr_assistant.assistant import (
    chat,
    get_employee,
    get_embedding_model
)
from src.hr_assistant.retrieval import hybrid_search

from src.hr_assistant.assistant import chat, get_employee

app = FastAPI(
    title="Nimbus HR Assistant API",
    description="Backend API for the HR Policy Assistant",
    version="1.0.0"
)


# Request structure for chat
class ChatRequest(BaseModel):
    employee_id: str
    message: str

class SearchRequest(BaseModel):
    employee_id: str
    query: str
    top_k: int = Field(default=5, ge=1, le=20)

# Health check
@app.get("/")
def home():
    return {
        "message": "Nimbus HR Assistant API is running!"
    }


# Check whether employee exists
@app.get("/employees/{employee_id}")
def employee_details(employee_id: str):
    try:
        return get_employee(employee_id)
    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )


# Chat endpoint
@app.post("/chat")
def chat_endpoint(request: ChatRequest):
    try:
        answer = chat(
            request.employee_id,
            request.message
        )

        return {
            "employee_id": request.employee_id,
            "question": request.message,
            "answer": answer
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

#Search endpoint
@app.post("/search")
def search_endpoint(request: SearchRequest):

    try:
        # 1. Get trusted employee profile
        employee = get_employee(request.employee_id)

        # 2. Perform hybrid retrieval
        results = hybrid_search(
            query=request.query,
            model=get_embedding_model(),
            office=employee["office"],
            employee_type=employee["employee_type"],
            top_k=request.top_k
        )

        # 3. Return relevant policy chunks
        return {
            "employee_id": request.employee_id,
            "query": request.query,
            "total_results": len(results),
            "results": [
                {
                    "content": item["content"],
                    "source": item["metadata"]["source"],
                    "section": item["metadata"]["section"],
                    "version": item["metadata"]["version"],
                    "score": item["score"]
                }
                for item in results
            ]
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Policy search failed."
        )

@app.post("/ingest")
def ingest_endpoint():
    try:
        # Run the existing ingestion pipeline
        ingest_policies()

        return {
            "status": "success",
            "message": "Policy ingestion completed successfully."
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Policy ingestion failed."
        )