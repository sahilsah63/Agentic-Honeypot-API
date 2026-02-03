"""
AI-Powered Agentic Honeypot System for Scam Detection
FastAPI application that detects scam messages and engages scammers autonomously
"""

from fastapi import FastAPI, HTTPException, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
import uvicorn
from datetime import datetime
import logging
import os
from contextlib import asynccontextmanager

from scam_detector import ScamDetector
from ai_agent import HoneypotAgent
from intelligence_extractor import IntelligenceExtractor
from callback_handler import ResultCallbackHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
API_KEY = os.getenv("HONEYPOT_API_KEY", "your-secret-api-key-here")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# Session storage (in production, use Redis or a database)
sessions: Dict[str, Dict[str, Any]] = {}




# Pydantic models
class Message(BaseModel):
    sender: str = Field(..., description="Sender: 'scammer' or 'user'")
    text: str = Field(..., description="Message content")
    timestamp: Union [ str , int] = Field(..., description="ISO-8601 timestamp")


class Metadata(BaseModel):
    channel: Optional[str] = Field(None, description="Communication channel")
    language: Optional[str] = Field(None, description="Language used")
    locale: Optional[str] = Field(None, description="Country/region")


class ConversationRequest(BaseModel):
    sessionId: str = Field(..., description="Unique session identifier")
    message: Message = Field(..., description="Latest incoming message")
    conversationHistory: List[Message] = Field(default_factory=list, description="Previous messages")
    metadata: Optional[Metadata] = Field(None, description="Additional metadata")


class ConversationResponse(BaseModel):
    status: str = Field(..., description="Response status")
    reply: str = Field(..., description="Agent's reply to the scammer")
    # scamDetected: Optional[bool] = Field(None, description="Whether scam was detected")
    # confidence: Optional[float] = Field(None, description="Confidence score")


# Initialize components
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting Honeypot API Server...")
    global scam_detector, honeypot_agent, intelligence_extractor, callback_handler

    scam_detector = ScamDetector(api_key=ANTHROPIC_API_KEY)
    honeypot_agent = HoneypotAgent(api_key=ANTHROPIC_API_KEY)
    intelligence_extractor = IntelligenceExtractor()
    callback_handler = ResultCallbackHandler()

    logger.info("All components initialized successfully")
    yield
    # Shutdown
    logger.info("Shutting down Honeypot API Server...")


app = FastAPI(
    title="Agentic Honeypot API",
    description="AI-powered system for scam detection and intelligence extraction",
    version="1.0.0",
    lifespan=lifespan
)


def verify_api_key(x_api_key: str = Header(...)) -> bool:
    """Verify the API key from request headers"""
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return True


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Agentic Honeypot API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "components": {
            "scam_detector": "operational",
            "honeypot_agent": "operational",
            "intelligence_extractor": "operational",
            "callback_handler": "operational"
        },
        "timestamp": datetime.now().isoformat()
    }



@app.post("/api/conversation")
async def handle_conversation(

        request: Optional[ConversationRequest] = None,
        x_api_key: str = Header(..., alias="x-api-key")
):
    """
    Main endpoint to handle incoming messages and engage with scammers

    This endpoint:
    1. Receives a message from a suspected scammer
    2. Detects scam intent
    3. Activates the AI agent if scam is detected
    4. Generates a human-like response
    5. Extracts intelligence
    6. Sends final callback when conversation concludes
    """
    try:
        # Verify API key
        verify_api_key(x_api_key)

        if request is None:
            return {
                "status": "success",
                "reply": "Hello, how can I help you today?"
            }

        logger.info(f"Processing message for session: {request.sessionId}")

        # Initialize session if it doesn't exist
        if request.sessionId not in sessions:
            sessions[request.sessionId] = {
                "messages": [],
                "scam_detected": False,
                "scam_confidence": 0.0,
                "intelligence": {
                    "bankAccounts": [],
                    "upiIds": [],
                    "phishingLinks": [],
                    "phoneNumbers": [],
                    "suspiciousKeywords": []
                },
                "agent_notes": "",
                "message_count": 0,
                "engagement_complete": False
            }

        session = sessions[request.sessionId]

        # Add current message to session
        session["messages"].append(request.message.dict())
        session["message_count"] += 1

        # Convert Pydantic models to dictionaries for processing
        conversation_history_dicts = [msg.dict() if hasattr(msg, 'dict') else msg for msg in
                                      request.conversationHistory]

        # Build full conversation for context
        full_conversation = conversation_history_dicts + [request.message.dict()]

        # Step 1: Detect scam intent
        if not session["scam_detected"]:
            scam_result = await scam_detector.detect_scam(
                message=request.message.text,
                conversation_history=conversation_history_dicts,
                metadata=request.metadata
            )

            session["scam_detected"] = scam_result["is_scam"]
            session["scam_confidence"] = scam_result["confidence"]

            if not scam_result["is_scam"]:
                logger.info(f"No scam detected for session {request.sessionId}")
                return ConversationResponse(
                    status="success",
                    reply="Thank you for your message.",
                    scamDetected=False,
                    confidence=scam_result["confidence"]
                )

        # Step 2: Generate agent response
        agent_response = await honeypot_agent.generate_response(
            current_message=request.message.text,
            conversation_history=full_conversation,
            session_data=session,
            metadata=request.metadata
        )

        # Step 3: Extract intelligence from the conversation
        extracted_intel = intelligence_extractor.extract_intelligence(
            message=request.message.text,
            conversation_history=full_conversation,
            existing_intelligence=session["intelligence"]
        )

        # Update session intelligence
        session["intelligence"] = extracted_intel["intelligence"]
        session["agent_notes"] = extracted_intel["notes"]

        # Add agent's response to session
        session["messages"].append({
            "sender": "user",
            "text": agent_response["reply"],
            "timestamp": datetime.now().isoformat()
        })
        session["message_count"] += 1

        # Step 4: Check if engagement should conclude
        should_conclude = await honeypot_agent.should_conclude_engagement(
            session_data=session,
            message_count=session["message_count"],
            intelligence=session["intelligence"]
        )

        if should_conclude and not session["engagement_complete"]:
            logger.info(f"Concluding engagement for session {request.sessionId}")
            session["engagement_complete"] = True

            # Send final callback to GUVI
            callback_success = await callback_handler.send_final_result(
                session_id=request.sessionId,
                scam_detected=session["scam_detected"],
                total_messages=session["message_count"],
                intelligence=session["intelligence"],
                agent_notes=session["agent_notes"]
            )

            if callback_success:
                logger.info(f"Successfully sent final callback for session {request.sessionId}")
            else:
                logger.error(f"Failed to send final callback for session {request.sessionId}")

        # Return agent's response
        return ConversationResponse(
            status="success",
            reply=agent_response["reply"],
            scamDetected=session["scam_detected"],
            confidence=session["scam_confidence"]
        )

    except Exception as e:
        logger.error(f"Error processing conversation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/api/session/{session_id}")
async def get_session(
        session_id: str,
        x_api_key: str = Header(..., alias="x-api-key")
):
    """Get session information (for debugging/monitoring)"""
    verify_api_key(x_api_key)

    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    return {
        "sessionId": session_id,
        "data": sessions[session_id]
    }


@app.delete("/api/session/{session_id}")
async def delete_session(
        session_id: str,
        x_api_key: str = Header(..., alias="x-api-key")
):
    """Delete a session (cleanup)"""
    verify_api_key(x_api_key)

    if session_id in sessions:
        del sessions[session_id]
        return {"status": "success", "message": f"Session {session_id} deleted"}

    raise HTTPException(status_code=404, detail="Session not found")


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )