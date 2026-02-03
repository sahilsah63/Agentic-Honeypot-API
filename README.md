# Agentic Honeypot for Scam Detection & Intelligence Extraction

An AI-powered honeypot system that detects scam messages, autonomously engages scammers with believable human-like personas, and extracts actionable intelligence.

## 🎯 Features

- **Intelligent Scam Detection**: Analyzes messages for scam patterns using both rule-based and AI-powered methods
- **Autonomous AI Agent**: Engages scammers with realistic human personas (concerned senior, busy professional, cautious user, etc.)
- **Multi-Turn Conversations**: Handles complex, adaptive conversations with scammers
- **Intelligence Extraction**: Automatically extracts phone numbers, UPI IDs, bank accounts, phishing links, and suspicious keywords
- **API-First Design**: RESTful API with authentication and comprehensive error handling
- **Automatic Reporting**: Sends final intelligence to GUVI evaluation endpoint
- **Production Ready**: Containerized with Docker, health checks, and logging

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Incoming Message                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    Scam Detector                             │
│  • Pattern matching                                          │
│  • Keyword analysis                                          │
│  • AI-powered deep analysis                                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                    [Scam Detected?]
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                   Honeypot Agent                             │
│  • Selects persona (senior, professional, cautious, etc.)    │
│  • Determines engagement strategy                            │
│  • Generates human-like responses                            │
│  • Adapts based on conversation flow                         │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Intelligence Extractor                          │
│  • Extracts phone numbers                                    │
│  • Identifies UPI IDs                                        │
│  • Captures bank account numbers                             │
│  • Detects phishing links                                    │
│  • Logs suspicious keywords                                  │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────┐
│               Callback Handler                               │
│  Sends final intelligence to GUVI endpoint                   │
└─────────────────────────────────────────────────────────────┘
```

## 📋 Requirements

- Python 3.11+
- Docker (optional, for containerized deployment)
- Required Python packages (see `requirements.txt`)

## 🚀 Quick Start

### Method 1: Local Setup

1. **Clone the repository**
```bash
git clone <repository-url>
cd agentic-honeypot
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env and set your API key
```

4. **Run the server**
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Method 2: Docker Deployment

1. **Build and run with Docker Compose**
```bash
docker-compose up -d
```

2. **Check logs**
```bash
docker-compose logs -f
```

3. **Stop the service**
```bash
docker-compose down
```

## 📡 API Documentation

### Base URL
```
http://localhost:8000
```

### Authentication
All endpoints (except health checks) require API key authentication:
```
x-api-key: your-secret-api-key-here
```

### Endpoints

#### 1. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "components": {
    "scam_detector": "operational",
    "honeypot_agent": "operational",
    "intelligence_extractor": "operational",
    "callback_handler": "operational"
  },
  "timestamp": "2026-01-21T10:15:30Z"
}
```

#### 2. Handle Conversation
```http
POST /api/conversation
Content-Type: application/json
x-api-key: your-secret-api-key-here
```

**Request Body (First Message):**
```json
{
  "sessionId": "unique-session-id",
  "message": {
    "sender": "scammer",
    "text": "Your bank account will be blocked today. Verify immediately.",
    "timestamp": "2026-01-21T10:15:30Z"
  },
  "conversationHistory": [],
  "metadata": {
    "channel": "SMS",
    "language": "English",
    "locale": "IN"
  }
}
```

**Request Body (Follow-up Message):**
```json
{
  "sessionId": "unique-session-id",
  "message": {
    "sender": "scammer",
    "text": "Share your UPI ID to avoid suspension.",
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
}
```

**Response:**
```json
{
  "status": "success",
  "reply": "Why is my account being suspended?",
  "scamDetected": true,
  "confidence": 0.85
}
```

#### 3. Get Session Information
```http
GET /api/session/{session_id}
x-api-key: your-secret-api-key-here
```

**Response:**
```json
{
  "sessionId": "unique-session-id",
  "data": {
    "messages": [...],
    "scam_detected": true,
    "intelligence": {
      "bankAccounts": ["123456789012"],
      "upiIds": ["scammer@paytm"],
      "phishingLinks": ["http://fake-site.com"],
      "phoneNumbers": ["+919876543210"],
      "suspiciousKeywords": ["urgent", "verify"]
    },
    "agent_notes": "Uses urgency tactics; Requests sensitive credentials"
  }
}
```

## 🧪 Testing

Run the test suite to verify API functionality:

```bash
python test_api.py
```

This will test:
- Health check endpoint
- Bank fraud scenario
- UPI fraud scenario
- Phishing scenario
- Multi-turn conversations
- Session retrieval

## 🎭 Agent Personas

The honeypot uses different personas based on the scam type:

1. **Concerned Senior**: Elderly, worried, not tech-savvy, trusting
2. **Busy Professional**: Impatient, wants quick solutions
3. **Cautious User**: Skeptical, asks verification questions
4. **Confused User**: Needs clarification, uncertain

## 🔍 Intelligence Extraction

The system automatically extracts:

- **Phone Numbers**: With international format normalization
- **UPI IDs**: Validates against known UPI handles
- **Bank Account Numbers**: 9-18 digit account numbers
- **IFSC Codes**: Standard bank codes
- **Phishing Links**: URLs and suspicious links
- **Email Addresses**: Contact information
- **Suspicious Keywords**: Categorized by tactics (urgency, threats, credentials, etc.)

## 📊 Engagement Strategy

The agent adapts its strategy based on message count:

1. **Messages 1-3**: Express concern, ask questions
2. **Messages 4-8**: Show slow compliance, extract details
3. **Messages 9-15**: Focus on intelligence extraction
4. **Messages 15+**: Start showing suspicion

## 🔒 Security Considerations

- **API Key Authentication**: All endpoints protected
- **Rate Limiting**: Implement in production
- **Input Validation**: All inputs validated with Pydantic
- **Error Handling**: Comprehensive exception handling
- **Logging**: Detailed logging for monitoring

## 🌐 Deployment

### Environment Variables

```bash
HONEYPOT_API_KEY=your-secret-api-key-here
ANTHROPIC_API_KEY=your-anthropic-api-key-here  # Optional
HOST=0.0.0.0
PORT=8000
LOG_LEVEL=INFO
```

### Docker Deployment

```bash
# Build
docker build -t agentic-honeypot .

# Run
docker run -d \
  -p 8000:8000 \
  -e HONEYPOT_API_KEY=your-secret-api-key \
  --name honeypot \
  agentic-honeypot
```

### Cloud Deployment

The API can be deployed to:
- **AWS**: EC2, ECS, or Lambda
- **Google Cloud**: Cloud Run or GKE
- **Azure**: Container Instances or AKS
- **DigitalOcean**: App Platform or Droplets
- **Heroku**: Container deployment

## 📈 Monitoring

### Health Checks

The API includes health check endpoints for monitoring:
- `/health` - Detailed component status
- `/` - Basic health check

### Logging

All components use structured logging:
```python
logger.info(f"Processing message for session: {session_id}")
logger.warning(f"Unexpected status code: {status}")
logger.error(f"Error processing conversation: {error}")
```

## 🔄 Callback to GUVI

When engagement concludes, the system automatically sends final intelligence to:

```
POST https://hackathon.guvi.in/api/updateHoneyPotFinalResult
```

**Payload:**
```json
{
  "sessionId": "abc123-session-id",
  "scamDetected": true,
  "totalMessagesExchanged": 18,
  "extractedIntelligence": {
    "bankAccounts": ["XXXX-XXXX-XXXX"],
    "upiIds": ["scammer@upi"],
    "phishingLinks": ["http://malicious-link.example"],
    "phoneNumbers": ["+91XXXXXXXXXX"],
    "suspiciousKeywords": ["urgent", "verify now", "account blocked"]
  },
  "agentNotes": "Scammer used urgency tactics and payment redirection"
}
```

## 🛠️ Customization

### Adding New Personas

Edit `ai_agent.py`:
```python
self.personas["new_persona"] = {
    "traits": ["trait1", "trait2"],
    "responses": [
        "Response 1",
        "Response 2"
    ]
}
```

### Adding Scam Patterns

Edit `scam_detector.py`:
```python
self.scam_keywords.extend([
    "new_keyword1",
    "new_keyword2"
])
```

### Custom Intelligence Extraction

Edit `intelligence_extractor.py`:
```python
self.patterns["new_pattern"] = [
    r'regex_pattern_here'
]
```

## 📝 License

This project is built for the GUVI Hackathon challenge.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📧 Support

For questions or issues, please open an issue in the repository.

---

**Built with ❤️ for scam prevention and cybersecurity**
