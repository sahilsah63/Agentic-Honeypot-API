"""
Intelligence Extraction Module
Extracts actionable intelligence from scam conversations
"""

import logging
import re
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class IntelligenceExtractor:
    """Extracts scam-related intelligence from conversations"""
    
    def __init__(self):
        # Regex patterns for various intelligence types
        self.patterns = {
            "phone_numbers": [
                r'\+?\d{1,3}[-.\s]?\d{10}',  # International format
                r'\+?\d{10,13}',  # Simple international
                r'\d{10}',  # Indian 10-digit
                r'\+91[-.\s]?\d{10}',  # India specific
            ],
            "upi_ids": [
                r'\b[\w\.-]+@[\w\.-]+\b',  # Generic UPI pattern
                r'\b\w+@paytm\b',
                r'\b\w+@ybl\b',
                r'\b\w+@oksbi\b',
                r'\b\w+@icici\b',
                r'\b\w+@hdfcbank\b',
                r'\b\w+@axisbank\b',
            ],
            "bank_accounts": [
                r'\b\d{9,18}\b',  # Account numbers (9-18 digits)
                r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',  # Formatted account
            ],
            "ifsc_codes": [
                r'\b[A-Z]{4}0[A-Z0-9]{6}\b',  # IFSC format
            ],
            "urls": [
                r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+',
                r'www\.[\w\.-]+\.[a-z]{2,}',
                r'\b[\w\.-]+\.(?:com|net|org|in|co\.in|xyz|tk|ml)\b',
            ],
            "email": [
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            ],
        }
        
        # Suspicious keywords for scam classification
        self.keyword_categories = {
            "urgency": [
                "urgent", "immediately", "now", "today", "asap", "hurry",
                "limited time", "expires", "deadline", "last chance"
            ],
            "threats": [
                "blocked", "suspended", "frozen", "locked", "deactivated",
                "terminated", "closed", "disabled", "cancelled", "penalty"
            ],
            "credential_requests": [
                "otp", "pin", "password", "cvv", "card number", "expiry",
                "upi", "security code", "verification code", "passcode"
            ],
            "verification": [
                "verify", "confirm", "authenticate", "validate", "update",
                "re-activate", "kyc", "check", "security check"
            ],
            "financial_lures": [
                "refund", "prize", "winner", "won", "cashback", "reward",
                "lottery", "free", "bonus", "offer", "discount", "gift"
            ],
            "authority": [
                "bank", "rbi", "income tax", "sebi", "police", "government",
                "official", "department", "ministry", "authority", "officer"
            ],
            "payment_methods": [
                "paytm", "phonepe", "gpay", "google pay", "bhim", "upi",
                "netbanking", "wallet", "transfer", "payment"
            ]
        }
    
    def extract_intelligence(
        self,
        message: str,
        conversation_history: List[Dict[str, Any]],
        existing_intelligence: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Extract intelligence from the current message and conversation
        
        Returns:
            {
                "intelligence": {
                    "bankAccounts": [...],
                    "upiIds": [...],
                    "phishingLinks": [...],
                    "phoneNumbers": [...],
                    "suspiciousKeywords": [...]
                },
                "notes": str
            }
        """
        
        # Start with existing intelligence
        intelligence = {
            "bankAccounts": list(existing_intelligence.get("bankAccounts", [])),
            "upiIds": list(existing_intelligence.get("upiIds", [])),
            "phishingLinks": list(existing_intelligence.get("phishingLinks", [])),
            "phoneNumbers": list(existing_intelligence.get("phoneNumbers", [])),
            "suspiciousKeywords": list(existing_intelligence.get("suspiciousKeywords", [])),
            "emailAddresses": list(existing_intelligence.get("emailAddresses", [])),
            "ifscCodes": list(existing_intelligence.get("ifscCodes", []))
        }
        
        # Combine current message with recent history for context
        full_text = message
        if conversation_history:
            # Include last 3 scammer messages for context
            scammer_messages = [
                msg.get("text", "")
                for msg in conversation_history[-6:]
                if msg.get("sender") == "scammer"
            ]
            full_text = " ".join(scammer_messages + [message])
        
        # Extract phone numbers
        phone_numbers = self._extract_by_patterns(full_text, self.patterns["phone_numbers"])
        for phone in phone_numbers:
            cleaned_phone = self._clean_phone_number(phone)
            if cleaned_phone and cleaned_phone not in intelligence["phoneNumbers"]:
                intelligence["phoneNumbers"].append(cleaned_phone)
        
        # Extract UPI IDs (but filter out common false positives)
        upi_ids = self._extract_by_patterns(full_text, self.patterns["upi_ids"])
        for upi in upi_ids:
            if self._is_valid_upi(upi) and upi not in intelligence["upiIds"]:
                intelligence["upiIds"].append(upi)
        
        # Extract URLs
        urls = self._extract_by_patterns(full_text, self.patterns["urls"])
        for url in urls:
            cleaned_url = self._clean_url(url)
            if cleaned_url and cleaned_url not in intelligence["phishingLinks"]:
                intelligence["phishingLinks"].append(cleaned_url)
        
        # Extract bank account numbers
        accounts = self._extract_by_patterns(full_text, self.patterns["bank_accounts"])
        for account in accounts:
            # Filter out phone numbers incorrectly matched as accounts
            if len(account) >= 9 and account not in intelligence["bankAccounts"]:
                # Don't add if it looks like a phone number
                if not (len(account) == 10 and account[0] in '6789'):
                    intelligence["bankAccounts"].append(account)
        
        # Extract IFSC codes
        ifsc_codes = self._extract_by_patterns(full_text, self.patterns["ifsc_codes"])
        for ifsc in ifsc_codes:
            if ifsc not in intelligence["ifscCodes"]:
                intelligence["ifscCodes"].append(ifsc)
        
        # Extract email addresses
        emails = self._extract_by_patterns(full_text, self.patterns["email"])
        for email in emails:
            if email not in intelligence["emailAddresses"]:
                intelligence["emailAddresses"].append(email)
        
        # Extract suspicious keywords
        keywords = self._extract_keywords(message)
        for keyword in keywords:
            if keyword not in intelligence["suspiciousKeywords"]:
                intelligence["suspiciousKeywords"].append(keyword)
        
        # Generate notes about scammer behavior
        notes = self._generate_notes(message, intelligence, conversation_history)
        
        return {
            "intelligence": intelligence,
            "notes": notes
        }
    
    def _extract_by_patterns(self, text: str, patterns: List[str]) -> List[str]:
        """Extract matches using regex patterns"""
        matches = []
        for pattern in patterns:
            found = re.findall(pattern, text, re.IGNORECASE)
            matches.extend(found)
        return list(set(matches))  # Remove duplicates
    
    def _clean_phone_number(self, phone: str) -> str:
        """Clean and validate phone number"""
        # Remove all non-digit characters
        cleaned = re.sub(r'\D', '', phone)
        
        # Indian numbers should be 10 digits or 12 with country code
        if len(cleaned) == 10:
            return f"+91{cleaned}"
        elif len(cleaned) == 12 and cleaned.startswith('91'):
            return f"+{cleaned}"
        elif len(cleaned) >= 10:
            # Take last 10 digits and add +91
            return f"+91{cleaned[-10:]}"
        
        return ""
    
    def _is_valid_upi(self, upi: str) -> bool:
        """Validate UPI ID"""
        # Must contain @ symbol
        if '@' not in upi:
            return False
        
        # Common UPI handles
        valid_handles = [
            'paytm', 'ybl', 'oksbi', 'icici', 'hdfcbank', 'axisbank',
            'ibl', 'upi', 'okaxis', 'airtel', 'fbl', 'yapl'
        ]
        
        handle = upi.split('@')[-1].lower()
        
        # Check if it's a known handle or looks like a UPI handle
        if any(vh in handle for vh in valid_handles):
            return True
        
        # Generic validation: handle should be alphanumeric
        if re.match(r'^[a-zA-Z0-9]+$', handle):
            return True
        
        return False
    
    def _clean_url(self, url: str) -> str:
        """Clean and validate URL"""
        url = url.strip()
        
        # Add http:// if missing
        if not url.startswith(('http://', 'https://')):
            if url.startswith('www.'):
                url = 'http://' + url
            else:
                url = 'http://' + url
        
        return url
    
    def _extract_keywords(self, message: str) -> List[str]:
        """Extract suspicious keywords from message"""
        message_lower = message.lower()
        keywords = []
        
        for category, words in self.keyword_categories.items():
            for word in words:
                if word in message_lower:
                    keywords.append(f"{category}:{word}")
        
        return keywords
    
    def _generate_notes(
        self,
        message: str,
        intelligence: Dict[str, Any],
        conversation_history: List[Dict[str, Any]]
    ) -> str:
        """Generate summary notes about scammer behavior"""
        
        notes = []
        message_lower = message.lower()
        
        # Analyze tactics
        if any(word in message_lower for word in ["urgent", "immediately", "now", "today"]):
            notes.append("Uses urgency tactics")
        
        if any(word in message_lower for word in ["blocked", "suspended", "frozen"]):
            notes.append("Threatens account suspension")
        
        if any(word in message_lower for word in ["otp", "pin", "password", "cvv"]):
            notes.append("Requests sensitive credentials")
        
        if intelligence.get("phishingLinks"):
            notes.append("Shares phishing links")
        
        if intelligence.get("upiIds"):
            notes.append("Requests UPI payment")
        
        if any(word in message_lower for word in ["bank", "rbi", "government", "police"]):
            notes.append("Impersonates authority")
        
        if any(word in message_lower for word in ["prize", "winner", "reward", "won"]):
            notes.append("Uses fake rewards/prizes")
        
        # Analyze conversation pattern
        if conversation_history:
            msg_count = len([m for m in conversation_history if m.get("sender") == "scammer"])
            if msg_count >= 5:
                notes.append("Persistent engagement")
        
        # Check for payment redirection
        if "upi" in message_lower or "payment" in message_lower or "transfer" in message_lower:
            notes.append("Attempts payment redirection")
        
        return "; ".join(notes) if notes else "Standard scam approach detected"
