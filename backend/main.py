"""FastAPI backend for Databricks Chatbot Application."""

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import uvicorn
from typing import Dict, Any, List
from pydantic import BaseModel

from config import settings
from backend.services.databricks_service import DatabricksService


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Databricks Chatbot API",
    description="FastAPI backend for connecting to Databricks Genie APIs",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Databricks service
databricks_service = DatabricksService()


# Pydantic models
class ChatMessage(BaseModel):
    """Chat message model."""
    message: str
    conversation_id: str = ""


class ChatResponse(BaseModel):
    """Chat response model."""
    response: str
    conversation_id: str
    metadata: Dict[str, Any] = {}


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "Databricks Chatbot API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test Databricks connection
        is_connected = await databricks_service.test_connection()
        return {
            "status": "healthy" if is_connected else "unhealthy",
            "databricks_connected": is_connected
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )


@app.post(f"{settings.api_v1_prefix}/chat", response_model=ChatResponse)
async def chat(message: ChatMessage):
    """Send message to Databricks Genie and get response."""
    try:
        logger.info(f"Received chat message: {message.message}")
        
        response = await databricks_service.send_message(
            message=message.message,
            conversation_id=message.conversation_id
        )
        
        return ChatResponse(
            response=response.get("response", ""),
            conversation_id=response.get("conversation_id", message.conversation_id),
            metadata=response.get("metadata", {})
        )
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get(f"{settings.api_v1_prefix}/conversations")
async def get_conversations():
    """Get list of conversations."""
    try:
        conversations = await databricks_service.get_conversations()
        return {"conversations": conversations}
    except Exception as e:
        logger.error(f"Error fetching conversations: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@app.delete(f"{settings.api_v1_prefix}/conversations/{{conversation_id}}")
async def delete_conversation(conversation_id: str):
    """Delete a conversation."""
    try:
        await databricks_service.delete_conversation(conversation_id)
        return {"message": "Conversation deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting conversation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        app,
        host=settings.fastapi_host,
        port=settings.fastapi_port,
        reload=settings.fastapi_debug
    )
