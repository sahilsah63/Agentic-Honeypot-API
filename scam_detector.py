"""
Scam Detection Module
Uses Claude AI to analyze messages and detect scam intent
"""

import logging
from typing import List, Dict, Any, Optional
import json

logger = logging.getLogger(__name__)


class ScamDetector:
    """Detects scam intent in messages using Claude AI"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
        # Common scam indicators
        self.scam_keywords = [
            # Urgency tactics
            "urgent", "immediately", "now", "today", "asap", "hurry",
            "limited time", "expires", "deadline",
            
            # Account threats
            "blocked", "suspended", "frozen", "locked", "deactivated",
            "terminated", "closed", "disabled",
            
            # Verification/authentication
            "verify", "confirm", "authenticate", "validate", "update details",
            "security check", "KYC", "re-activate",
            
            # Payment/financial
            "refund", "prize", "winner", "cashback", "reward", "lottery",
            "free", "bonus", "offer", "discount",
            
            # Credential requests
            "OTP", "PIN", "password", "CVV", "card number", "expiry",
            "UPI", "bank account", "IFSC", "account number",
            
            # Authority impersonation
            "bank", "RBI", "income tax", "SEBI", "police", "government",
            "official", "department", "ministry",
            
            # Action requests
            "click here", "link", "download", "install", "call us",
            "reply", "send", "share", "provide", "submit"
        ]
    
    async def detect_scam(
        self,
        message: str,
        conversation_history: List[Dict[str, Any]],
        metadata: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Analyze a message to detect scam intent
        
        Returns:
            {
                "is_scam": bool,
                "confidence": float,
                "scam_type": str,
                "indicators": List[str],
                "reasoning": str
            }
        """
        try:
            # Quick keyword-based pre-check
            keyword_score = self._keyword_analysis(message)
            
            # If very low keyword score, likely not a scam
            if keyword_score < 0.1:
                return {
                    "is_scam": False,
                    "confidence": 0.0,
                    "scam_type": "none",
                    "indicators": [],
                    "reasoning": "No scam indicators detected"
                }
            
            # Use Claude for deep analysis
            analysis = await self._ai_analysis(message, conversation_history, metadata)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error in scam detection: {str(e)}")
            # Default to cautious detection on error
            return {
                "is_scam": True,
                "confidence": 0.5,
                "scam_type": "unknown",
                "indicators": ["error_in_detection"],
                "reasoning": "Error occurred, treating as potential scam"
            }
    
    def _keyword_analysis(self, message: str) -> float:
        """Quick keyword-based scoring"""
        message_lower = message.lower()
        matches = sum(1 for keyword in self.scam_keywords if keyword in message_lower)
        return min(matches / 5.0, 1.0)  # Normalize to 0-1
    
    async def _ai_analysis(
        self,
        message: str,
        conversation_history: List[Dict[str, Any]],
        metadata: Optional[Any]
    ) -> Dict[str, Any]:
        """Deep analysis using Claude AI"""
        
        # Build context
        context = self._build_context(message, conversation_history, metadata)
        
        # Create prompt for Claude
        prompt = f"""You are a scam detection system. Analyze the following message and conversation context to determine if it's a scam attempt.

MESSAGE TO ANALYZE:
{message}

CONVERSATION CONTEXT:
{context}

ANALYSIS INSTRUCTIONS:
1. Determine if this is a scam attempt (yes/no)
2. Assess confidence level (0.0 to 1.0)
3. Identify scam type (phishing, UPI fraud, bank fraud, fake offer, impersonation, or none)
4. List specific indicators found
5. Provide reasoning

Consider these scam patterns:
- Urgency tactics ("act now", "today only")
- Account threats ("will be blocked", "suspended")
- Credential requests (OTP, PIN, password, CVV, UPI ID)
- Authority impersonation (bank, government, police)
- Too-good-to-be-true offers (prizes, rewards, refunds)
- Suspicious links or downloads
- Pressure to bypass official channels

Respond ONLY with valid JSON in this exact format:
{{
  "is_scam": true/false,
  "confidence": 0.0-1.0,
  "scam_type": "phishing|upi_fraud|bank_fraud|fake_offer|impersonation|none",
  "indicators": ["indicator1", "indicator2"],
  "reasoning": "brief explanation"
}}"""

        try:
            # In a real implementation, call Claude API here
            # For now, use rule-based logic with the keyword analysis
            
            message_lower = message.lower()
            
            # Detect various scam patterns
            is_scam = False
            confidence = 0.0
            scam_type = "none"
            indicators = []
            
            # Check for account threats
            if any(word in message_lower for word in ["blocked", "suspended", "frozen", "locked"]):
                indicators.append("account_threat")
                confidence += 0.3
            
            # Check for urgency
            if any(word in message_lower for word in ["urgent", "immediately", "today", "now"]):
                indicators.append("urgency_tactic")
                confidence += 0.2
            
            # Check for credential requests
            if any(word in message_lower for word in ["otp", "pin", "password", "cvv", "upi", "account number"]):
                indicators.append("credential_request")
                confidence += 0.4
                scam_type = "upi_fraud" if "upi" in message_lower else "bank_fraud"
            
            # Check for verification requests
            if any(word in message_lower for word in ["verify", "confirm", "authenticate"]):
                indicators.append("verification_request")
                confidence += 0.2
            
            # Check for links
            if "http" in message_lower or "www." in message_lower or "click" in message_lower:
                indicators.append("suspicious_link")
                confidence += 0.3
                if scam_type == "none":
                    scam_type = "phishing"
            
            # Check for prizes/offers
            if any(word in message_lower for word in ["prize", "winner", "won", "reward", "free"]):
                indicators.append("fake_offer")
                confidence += 0.3
                if scam_type == "none":
                    scam_type = "fake_offer"
            
            # Check for authority impersonation
            if any(word in message_lower for word in ["bank", "rbi", "income tax", "police", "government"]):
                indicators.append("authority_impersonation")
                confidence += 0.2
                if scam_type == "none":
                    scam_type = "impersonation"
            
            confidence = min(confidence, 1.0)
            is_scam = confidence >= 0.4
            
            if not is_scam:
                scam_type = "none"
                indicators = []
            
            reasoning = f"Detected {len(indicators)} scam indicators: {', '.join(indicators) if indicators else 'none'}"
            
            return {
                "is_scam": is_scam,
                "confidence": round(confidence, 2),
                "scam_type": scam_type,
                "indicators": indicators,
                "reasoning": reasoning
            }
            
        except Exception as e:
            logger.error(f"Error in AI analysis: {str(e)}")
            return {
                "is_scam": True,
                "confidence": 0.5,
                "scam_type": "unknown",
                "indicators": ["analysis_error"],
                "reasoning": f"Analysis error: {str(e)}"
            }
    
    def _build_context(
        self,
        message: str,
        conversation_history: List[Dict[str, Any]],
        metadata: Optional[Any]
    ) -> str:
        """Build conversation context for analysis"""
        context_parts = []
        
        if conversation_history:
            context_parts.append("Previous messages:")
            for msg in conversation_history[-5:]:  # Last 5 messages
                sender = msg.get("sender", "unknown")
                text = msg.get("text", "")
                context_parts.append(f"  {sender}: {text}")
        else:
            context_parts.append("No previous messages (first contact)")
        
        if metadata:
            context_parts.append(f"\nChannel: {getattr(metadata, 'channel', 'unknown')}")
            context_parts.append(f"Language: {getattr(metadata, 'language', 'unknown')}")
            context_parts.append(f"Locale: {getattr(metadata, 'locale', 'unknown')}")
        
        return "\n".join(context_parts)
