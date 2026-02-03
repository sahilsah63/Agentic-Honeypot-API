"""
Callback Handler Module
Sends final intelligence results to GUVI evaluation endpoint
"""

import logging
import aiohttp
import asyncio
from typing import Dict, Any

logger = logging.getLogger(__name__)


class ResultCallbackHandler:
    """Handles sending final results to GUVI evaluation endpoint"""
    
    def __init__(self):
        self.callback_url = "https://hackathon.guvi.in/api/updateHoneyPotFinalResult"
        self.timeout = 10  # seconds
        self.max_retries = 3
    
    async def send_final_result(
        self,
        session_id: str,
        scam_detected: bool,
        total_messages: int,
        intelligence: Dict[str, Any],
        agent_notes: str
    ) -> bool:
        """
        Send final extracted intelligence to GUVI evaluation endpoint
        
        Args:
            session_id: Unique session identifier
            scam_detected: Whether scam was confirmed
            total_messages: Total number of messages exchanged
            intelligence: Extracted intelligence data
            agent_notes: Summary of scammer behavior
        
        Returns:
            bool: True if callback was successful, False otherwise
        """
        
        # Prepare payload
        payload = {
            "sessionId": session_id,
            "scamDetected": scam_detected,
            "totalMessagesExchanged": total_messages,
            "extractedIntelligence": {
                "bankAccounts": intelligence.get("bankAccounts", []),
                "upiIds": intelligence.get("upiIds", []),
                "phishingLinks": intelligence.get("phishingLinks", []),
                "phoneNumbers": intelligence.get("phoneNumbers", []),
                "suspiciousKeywords": intelligence.get("suspiciousKeywords", [])
            },
            "agentNotes": agent_notes
        }
        
        logger.info(f"Preparing to send final result for session {session_id}")
        logger.info(f"Payload: {payload}")
        
        # Try sending with retries
        for attempt in range(1, self.max_retries + 1):
            try:
                success = await self._send_request(payload, attempt)
                if success:
                    logger.info(f"Successfully sent final result for session {session_id}")
                    return True
                
            except Exception as e:
                logger.error(f"Attempt {attempt} failed: {str(e)}")
                
                if attempt < self.max_retries:
                    wait_time = attempt * 2  # Exponential backoff
                    logger.info(f"Retrying in {wait_time} seconds...")
                    await asyncio.sleep(wait_time)
        
        logger.error(f"Failed to send final result after {self.max_retries} attempts")
        return False
    
    async def _send_request(self, payload: Dict[str, Any], attempt: int) -> bool:
        """Send HTTP POST request to callback endpoint"""
        
        headers = {
            "Content-Type": "application/json",
        }
        
        timeout = aiohttp.ClientTimeout(total=self.timeout)
        
        try:
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(
                    self.callback_url,
                    json=payload,
                    headers=headers
                ) as response:
                    
                    # Log response
                    status = response.status
                    logger.info(f"Attempt {attempt}: HTTP {status}")
                    
                    # Read response body
                    try:
                        response_data = await response.json()
                        logger.info(f"Response: {response_data}")
                    except:
                        response_text = await response.text()
                        logger.info(f"Response: {response_text}")
                    
                    # Check if successful (2xx status codes)
                    if 200 <= status < 300:
                        return True
                    else:
                        logger.warning(f"Unexpected status code: {status}")
                        return False
                    
        except aiohttp.ClientError as e:
            logger.error(f"HTTP client error: {str(e)}")
            raise
        
        except asyncio.TimeoutError:
            logger.error(f"Request timeout after {self.timeout} seconds")
            raise
        
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            raise
    
    def validate_payload(self, payload: Dict[str, Any]) -> bool:
        """Validate payload before sending"""
        
        required_fields = [
            "sessionId",
            "scamDetected",
            "totalMessagesExchanged",
            "extractedIntelligence",
            "agentNotes"
        ]
        
        # Check required fields
        for field in required_fields:
            if field not in payload:
                logger.error(f"Missing required field: {field}")
                return False
        
        # Validate extractedIntelligence structure
        intelligence = payload.get("extractedIntelligence", {})
        required_intel_fields = [
            "bankAccounts",
            "upiIds",
            "phishingLinks",
            "phoneNumbers",
            "suspiciousKeywords"
        ]
        
        for field in required_intel_fields:
            if field not in intelligence:
                logger.error(f"Missing intelligence field: {field}")
                return False
            
            if not isinstance(intelligence[field], list):
                logger.error(f"Field {field} must be a list")
                return False
        
        return True
