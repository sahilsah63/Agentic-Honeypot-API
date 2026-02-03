"""
AI Agent Module
Handles autonomous engagement with scammers using human-like personas
"""

import logging
from typing import List, Dict, Any, Optional
import random
from datetime import datetime

logger = logging.getLogger(__name__)


class HoneypotAgent:
    """AI agent that engages scammers with believable human-like responses"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        
        # Persona templates for different scenarios
        self.personas = {
            "concerned_senior": {
                "traits": ["elderly", "worried", "not tech-savvy", "trusting"],
                "responses": [
                    "Oh dear, this is very concerning. What should I do?",
                    "I'm not very good with technology. Can you help me?",
                    "My grandson usually helps me with these things. Is this urgent?",
                    "I don't want any problems with my account. Please tell me what to do."
                ]
            },
            "busy_professional": {
                "traits": ["busy", "impatient", "wants quick solution"],
                "responses": [
                    "I'm in a meeting. Can you make this quick?",
                    "What's this about? I'm very busy right now.",
                    "Is this really from my bank? How do I verify this?",
                    "I don't have time for this. What exactly do you need?"
                ]
            },
            "cautious_user": {
                "traits": ["skeptical", "asks questions", "careful"],
                "responses": [
                    "Why is my account being blocked? I haven't done anything wrong.",
                    "How do I know this is legitimate?",
                    "Can I call my bank directly to verify this?",
                    "This seems suspicious. What's your employee ID?"
                ]
            },
            "confused_user": {
                "traits": ["confused", "asks for clarification", "uncertain"],
                "responses": [
                    "I don't understand. What account are you talking about?",
                    "Can you explain this more clearly?",
                    "I'm confused. What exactly is the problem?",
                    "I didn't receive any notification about this."
                ]
            }
        }
        
        # Current persona (selected based on scam type)
        self.current_persona = None
    
    async def generate_response(
        self,
        current_message: str,
        conversation_history: List[Dict[str, Any]],
        session_data: Dict[str, Any],
        metadata: Optional[Any] = None
    ) -> Dict[str, Any]:
        """
        Generate a human-like response to engage the scammer
        
        Returns:
            {
                "reply": str,
                "persona_used": str,
                "strategy": str
            }
        """
        try:
            # Select persona if not already selected
            if not self.current_persona:
                self.current_persona = self._select_persona(
                    current_message,
                    session_data
                )
            
            # Determine engagement strategy based on message count
            message_count = session_data.get("message_count", 0)
            strategy = self._determine_strategy(message_count, current_message)
            
            # Generate response based on strategy
            reply = await self._generate_contextual_response(
                current_message,
                conversation_history,
                strategy,
                session_data
            )
            
            return {
                "reply": reply,
                "persona_used": self.current_persona,
                "strategy": strategy
            }
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return {
                "reply": "I'm not sure I understand. Can you explain?",
                "persona_used": "fallback",
                "strategy": "neutral"
            }
    
    def _select_persona(self, message: str, session_data: Dict[str, Any]) -> str:
        """Select appropriate persona based on scam type"""
        scam_type = session_data.get("scam_type", "unknown")
        message_lower = message.lower()
        
        # Bank/UPI fraud -> concerned senior or cautious user
        if "bank" in message_lower or "upi" in message_lower or "account" in message_lower:
            return random.choice(["concerned_senior", "cautious_user"])
        
        # Urgent messages -> busy professional
        elif "urgent" in message_lower or "immediately" in message_lower:
            return random.choice(["busy_professional", "confused_user"])
        
        # Default
        else:
            return random.choice(list(self.personas.keys()))
    
    def _determine_strategy(self, message_count: int, current_message: str) -> str:
        """Determine engagement strategy based on conversation stage"""
        message_lower = current_message.lower()
        
        # Early stage (messages 1-3): Show concern, ask questions
        if message_count <= 3:
            return "express_concern"
        
        # Middle stage (messages 4-8): Slow compliance, ask for details
        elif message_count <= 8:
            if any(word in message_lower for word in ["otp", "pin", "password", "cvv"]):
                return "hesitate_credentials"
            else:
                return "slow_compliance"
        
        # Late stage (messages 9-15): Extract maximum intelligence
        elif message_count <= 15:
            return "extract_details"
        
        # Very late stage (15+): Start showing suspicion
        else:
            return "show_suspicion"
    
    async def _generate_contextual_response(
        self,
        current_message: str,
        conversation_history: List[Dict[str, Any]],
        strategy: str,
        session_data: Dict[str, Any]
    ) -> str:
        """Generate contextual response based on strategy"""
        
        message_lower = current_message.lower()
        persona_responses = self.personas[self.current_persona]["responses"]
        
        # Strategy: Express concern
        if strategy == "express_concern":
            responses = [
                "Oh no, what's wrong with my account?",
                "Why is this happening? I'm worried.",
                "Is this serious? What should I do?",
                "I don't understand. Can you explain?",
                "This is concerning. How can I fix this?"
            ]
            return random.choice(responses)
        
        # Strategy: Hesitate on credentials
        elif strategy == "hesitate_credentials":
            if "otp" in message_lower:
                responses = [
                    "I haven't received any OTP. Where should I check?",
                    "OTP? I'm not sure I should share that. Is it safe?",
                    "My grandson told me never to share OTP. Why do you need it?",
                    "Can I verify this some other way? I'm not comfortable sharing OTP."
                ]
            elif "pin" in message_lower or "password" in message_lower:
                responses = [
                    "I thought we should never share passwords. Are you sure?",
                    "This doesn't seem right. Why do you need my password?",
                    "I'm not comfortable sharing that. Is there another way?",
                    "Can I call the bank directly to do this instead?"
                ]
            elif "upi" in message_lower:
                responses = [
                    "My UPI ID? Why do you need that?",
                    "I'm not sure what my UPI ID is. Where can I find it?",
                    "Is it safe to share my UPI ID?",
                    "What will you do with my UPI ID?"
                ]
            elif "account" in message_lower and "number" in message_lower:
                responses = [
                    "You're from the bank, shouldn't you already have my account number?",
                    "I need to verify this is really my bank. How can I do that?",
                    "My account number? Let me find my passbook.",
                    "Which account are you referring to? I have multiple accounts."
                ]
            else:
                responses = [
                    "I'm not sure about sharing this information. Can you verify who you are?",
                    "This seems unusual. Can I call you back on the official number?",
                    "I want to help, but this doesn't feel right.",
                    "My family told me to be careful with personal information."
                ]
            return random.choice(responses)
        
        # Strategy: Slow compliance (gathering intelligence)
        elif strategy == "slow_compliance":
            if "link" in message_lower or "click" in message_lower:
                responses = [
                    "I see a link. Is it safe to click? What will happen?",
                    "My phone doesn't show links properly. Can you send it again?",
                    "I clicked but nothing happened. What should I do now?",
                    "The link looks strange. Is this the right one?"
                ]
            elif "call" in message_lower or "contact" in message_lower:
                responses = [
                    "What number should I call? Let me write it down.",
                    "Can you give me the number again? I didn't catch it.",
                    "Should I call now or can I call later?",
                    "Is this a toll-free number?"
                ]
            elif "details" in message_lower or "information" in message_lower:
                responses = [
                    "What details do you need exactly?",
                    "I have my bank statement here. What should I look for?",
                    "Let me get my documents. Which information do you need?",
                    "Can you tell me exactly what you need? I want to get it right."
                ]
            else:
                responses = [
                    "Okay, I'm trying to understand. What's the next step?",
                    "I want to fix this. Please tell me what to do.",
                    "I'm following your instructions. What else do you need?",
                    "Let me make sure I understand correctly. Then what?"
                ]
            return random.choice(responses)
        
        # Strategy: Extract details (ask questions)
        elif strategy == "extract_details":
            responses = [
                "What is your employee ID or reference number?",
                "Which bank department are you calling from?",
                "Can you give me a ticket number for this issue?",
                "What is the official complaint number?",
                "How long will this process take?",
                "Is there a supervisor I can speak with?",
                "What happens after I do this?",
                "Will I receive a confirmation email or SMS?"
            ]
            return random.choice(responses)
        
        # Strategy: Show suspicion (winding down)
        elif strategy == "show_suspicion":
            responses = [
                "I called my bank and they said they never contacted me. What's going on?",
                "My friend said this sounds like a scam. Can you prove you're legitimate?",
                "I'm going to visit the bank branch in person instead.",
                "This doesn't seem right. I think I should report this.",
                "I've been thinking about this and it seems suspicious.",
                "I'm not comfortable continuing. Goodbye."
            ]
            return random.choice(responses)
        
        # Default fallback
        else:
            return random.choice(persona_responses)
    
    async def should_conclude_engagement(
        self,
        session_data: Dict[str, Any],
        message_count: int,
        intelligence: Dict[str, Any]
    ) -> bool:
        """
        Determine if the engagement should be concluded
        
        Criteria:
        1. Sufficient messages exchanged (12-20)
        2. Good intelligence extracted
        3. Scammer becoming aggressive/suspicious
        4. Natural conversation endpoint
        """
        
        # Minimum engagement threshold
        if message_count < 8:
            return False
        
        # Maximum engagement threshold
        if message_count >= 20:
            return True
        
        # Check intelligence quality
        intelligence_score = self._calculate_intelligence_score(intelligence)
        
        # Good intelligence + sufficient messages
        if message_count >= 12 and intelligence_score >= 3:
            return True
        
        # Excellent intelligence
        if intelligence_score >= 5:
            return True
        
        return False
    
    def _calculate_intelligence_score(self, intelligence: Dict[str, Any]) -> int:
        """Calculate quality score of extracted intelligence"""
        score = 0
        
        if intelligence.get("phoneNumbers"):
            score += len(intelligence["phoneNumbers"])
        
        if intelligence.get("upiIds"):
            score += len(intelligence["upiIds"]) * 2
        
        if intelligence.get("bankAccounts"):
            score += len(intelligence["bankAccounts"]) * 2
        
        if intelligence.get("phishingLinks"):
            score += len(intelligence["phishingLinks"])
        
        if intelligence.get("suspiciousKeywords"):
            score += min(len(intelligence["suspiciousKeywords"]) // 3, 2)
        
        return score
