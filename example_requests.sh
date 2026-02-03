# Example cURL Commands for Testing the Honeypot API

## Health Check
curl -X GET http://localhost:8000/health

## Basic Root Check
curl -X GET http://localhost:8000/

## Test Bank Fraud Scam - First Message
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-secret-api-key-here" \
  -d '{
    "sessionId": "test-bank-001",
    "message": {
      "sender": "scammer",
      "text": "Your bank account will be blocked today. Verify immediately by calling 9876543210.",
      "timestamp": "2026-01-21T10:15:30Z"
    },
    "conversationHistory": [],
    "metadata": {
      "channel": "SMS",
      "language": "English",
      "locale": "IN"
    }
  }'

## Test UPI Fraud Scam
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-secret-api-key-here" \
  -d '{
    "sessionId": "test-upi-001",
    "message": {
      "sender": "scammer",
      "text": "Congratulations! You won Rs.50,000 cashback. Send money to scammer@paytm to claim your prize.",
      "timestamp": "2026-01-21T10:20:30Z"
    },
    "conversationHistory": [],
    "metadata": {
      "channel": "WhatsApp",
      "language": "English",
      "locale": "IN"
    }
  }'

## Test Phishing Scam
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-secret-api-key-here" \
  -d '{
    "sessionId": "test-phish-001",
    "message": {
      "sender": "scammer",
      "text": "Click here to verify your account: http://fake-bank-login.xyz/verify",
      "timestamp": "2026-01-21T10:25:30Z"
    },
    "conversationHistory": [],
    "metadata": {
      "channel": "Email",
      "language": "English",
      "locale": "IN"
    }
  }'

## Test Follow-up Message in Conversation
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-secret-api-key-here" \
  -d '{
    "sessionId": "test-bank-001",
    "message": {
      "sender": "scammer",
      "text": "Share your UPI ID and OTP to avoid account suspension. Time is running out!",
      "timestamp": "2026-01-21T10:17:10Z"
    },
    "conversationHistory": [
      {
        "sender": "scammer",
        "text": "Your bank account will be blocked today. Verify immediately.",
        "timestamp": "2026-01-21T10:15:30Z"
      },
      {
        "sender": "user",
        "text": "Why will my account be blocked?",
        "timestamp": "2026-01-21T10:16:10Z"
      }
    ],
    "metadata": {
      "channel": "SMS",
      "language": "English",
      "locale": "IN"
    }
  }'

## Get Session Information
curl -X GET http://localhost:8000/api/session/test-bank-001 \
  -H "x-api-key: your-secret-api-key-here"

## Delete Session
curl -X DELETE http://localhost:8000/api/session/test-bank-001 \
  -H "x-api-key: your-secret-api-key-here"

## Test with Invalid API Key (should return 401)
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: wrong-key" \
  -d '{
    "sessionId": "test-001",
    "message": {
      "sender": "scammer",
      "text": "Test message",
      "timestamp": "2026-01-21T10:15:30Z"
    },
    "conversationHistory": [],
    "metadata": {
      "channel": "SMS",
      "language": "English",
      "locale": "IN"
    }
  }'

## Complex Multi-Turn Conversation
# First message
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-secret-api-key-here" \
  -d '{
    "sessionId": "test-multi-001",
    "message": {
      "sender": "scammer",
      "text": "Your account has suspicious activity. Verify now or it will be locked.",
      "timestamp": "2026-01-21T10:30:00Z"
    },
    "conversationHistory": [],
    "metadata": {"channel": "SMS", "language": "English", "locale": "IN"}
  }'

# Save the reply from above, then send second message with conversation history
# (Replace USER_REPLY with actual reply from first request)
curl -X POST http://localhost:8000/api/conversation \
  -H "Content-Type: application/json" \
  -H "x-api-key: your-secret-api-key-here" \
  -d '{
    "sessionId": "test-multi-001",
    "message": {
      "sender": "scammer",
      "text": "I need your account number and UPI ID for verification.",
      "timestamp": "2026-01-21T10:31:00Z"
    },
    "conversationHistory": [
      {
        "sender": "scammer",
        "text": "Your account has suspicious activity. Verify now or it will be locked.",
        "timestamp": "2026-01-21T10:30:00Z"
      },
      {
        "sender": "user",
        "text": "USER_REPLY",
        "timestamp": "2026-01-21T10:30:30Z"
      }
    ],
    "metadata": {"channel": "SMS", "language": "English", "locale": "IN"}
  }'
