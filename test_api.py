"""
Test script for the Honeypot API
Tests various scam scenarios and validates responses
"""

import requests
import json
from datetime import datetime
import time

# Configuration
BASE_URL = "http://localhost:8000"
API_KEY = "my-super-secret-key-12345"

headers = {
    "x-api-key": API_KEY,
    "Content-Type": "application/json"
}


def test_health_check():
    """Test the health check endpoint"""
    print("\n=== Testing Health Check ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200


def test_bank_fraud_scenario():
    """Test bank fraud scam detection"""
    print("\n=== Testing Bank Fraud Scenario ===")
    
    session_id = f"test-bank-{int(time.time())}"
    
    # First message - scammer initiates
    message1 = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Your bank account will be blocked today. Verify immediately by calling 9876543210.",
            "timestamp": datetime.now().isoformat()
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    response1 = requests.post(
        f"{BASE_URL}/api/conversation",
        headers=headers,
        json=message1
    )
    print(f"\nMessage 1 Response: {response1.status_code}")
    print(json.dumps(response1.json(), indent=2))
    
    if response1.status_code != 200:
        return False
    
    reply1 = response1.json()["reply"]
    
    # Second message - scammer responds
    message2 = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Share your UPI ID and OTP to avoid account suspension. Time is running out!",
            "timestamp": datetime.now().isoformat()
        },
        "conversationHistory": [
            message1["message"],
            {
                "sender": "user",
                "text": reply1,
                "timestamp": datetime.now().isoformat()
            }
        ],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    response2 = requests.post(
        f"{BASE_URL}/api/conversation",
        headers=headers,
        json=message2
    )
    print(f"\nMessage 2 Response: {response2.status_code}")
    print(json.dumps(response2.json(), indent=2))
    
    return response2.status_code == 200


def test_upi_fraud_scenario():
    """Test UPI fraud scam detection"""
    print("\n=== Testing UPI Fraud Scenario ===")
    
    session_id = f"test-upi-{int(time.time())}"
    
    message = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Congratulations! You won ₹50,000 cashback. Send money to scammer@paytm to claim your prize.",
            "timestamp": datetime.now().isoformat()
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "WhatsApp",
            "language": "English",
            "locale": "IN"
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/api/conversation",
        headers=headers,
        json=message
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    return response.status_code == 200


def test_phishing_scenario():
    """Test phishing link detection"""
    print("\n=== Testing Phishing Scenario ===")
    
    session_id = f"test-phish-{int(time.time())}"
    
    message = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Click here to verify your account: http://fake-bank-login.xyz/verify",
            "timestamp": datetime.now().isoformat()
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "Email",
            "language": "English",
            "locale": "IN"
        }
    }
    
    response = requests.post(
        f"{BASE_URL}/api/conversation",
        headers=headers,
        json=message
    )
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    return response.status_code == 200


def test_multi_turn_conversation():
    """Test multi-turn conversation engagement"""
    print("\n=== Testing Multi-Turn Conversation ===")
    
    session_id = f"test-multi-{int(time.time())}"
    conversation_history = []
    
    messages = [
        "Your account has suspicious activity. Verify now.",
        "I need your account number and UPI ID for verification.",
        "Also send the OTP you receive on your phone.",
        "This is urgent. Your account will be locked in 1 hour.",
        "Transfer ₹1 to 9876543210@paytm to complete verification."
    ]
    
    for i, msg_text in enumerate(messages):
        message = {
            "sessionId": session_id,
            "message": {
                "sender": "scammer",
                "text": msg_text,
                "timestamp": datetime.now().isoformat()
            },
            "conversationHistory": conversation_history.copy(),
            "metadata": {
                "channel": "SMS",
                "language": "English",
                "locale": "IN"
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/conversation",
            headers=headers,
            json=message
        )
        
        print(f"\nTurn {i+1}:")
        print(f"Scammer: {msg_text}")
        
        if response.status_code == 200:
            reply = response.json()["reply"]
            print(f"Agent: {reply}")
            
            # Update conversation history
            conversation_history.append(message["message"])
            conversation_history.append({
                "sender": "user",
                "text": reply,
                "timestamp": datetime.now().isoformat()
            })
        else:
            print(f"Error: {response.status_code}")
            return False
        
        time.sleep(1)  # Brief pause between messages
    
    return True


def test_session_retrieval():
    """Test session data retrieval"""
    print("\n=== Testing Session Retrieval ===")
    
    # Create a session first
    session_id = f"test-retrieve-{int(time.time())}"
    
    message = {
        "sessionId": session_id,
        "message": {
            "sender": "scammer",
            "text": "Test message for session retrieval",
            "timestamp": datetime.now().isoformat()
        },
        "conversationHistory": [],
        "metadata": {
            "channel": "SMS",
            "language": "English",
            "locale": "IN"
        }
    }
    
    requests.post(f"{BASE_URL}/api/conversation", headers=headers, json=message)
    
    # Now retrieve the session
    response = requests.get(
        f"{BASE_URL}/api/session/{session_id}",
        headers=headers
    )
    
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))
    
    return response.status_code == 200


def run_all_tests():
    """Run all test scenarios"""
    print("=" * 60)
    print("AGENTIC HONEYPOT API - TEST SUITE")
    print("=" * 60)
    
    tests = [
        ("Health Check", test_health_check),
        ("Bank Fraud Scenario", test_bank_fraud_scenario),
        ("UPI Fraud Scenario", test_upi_fraud_scenario),
        ("Phishing Scenario", test_phishing_scenario),
        ("Multi-Turn Conversation", test_multi_turn_conversation),
        ("Session Retrieval", test_session_retrieval),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, "PASSED" if result else "FAILED"))
        except Exception as e:
            print(f"\nError in {test_name}: {str(e)}")
            results.append((test_name, "ERROR"))
        
        time.sleep(2)  # Pause between tests
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for test_name, status in results:
        status_symbol = "✓" if status == "PASSED" else "✗"
        print(f"{status_symbol} {test_name}: {status}")
    
    passed = sum(1 for _, status in results if status == "PASSED")
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")


if __name__ == "__main__":
    run_all_tests()
