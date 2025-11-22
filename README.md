# Databricks Chatbot Application

A modern chatbot application built with **Dash** (frontend) and **FastAPI** (backend) that connects to Databricks Genie APIs for intelligent data conversations.

## 🌟 Features

- **Modern Web Interface**: Beautiful, responsive chat interface built with Dash and Bootstrap
- **FastAPI Backend**: High-performance API server with automatic documentation
- **Databricks Integration**: Connect to Databricks Genie APIs for data-powered conversations
- **Real-time Chat**: Instant messaging with typing indicators and message history
- **Conversation Management**: Create new chats, view history, and export conversations
- **Health Monitoring**: Real-time connection status monitoring
- **Easy Deployment**: Single command to start both frontend and backend

## 🏗️ Architecture

```
┌─────────────────┐    HTTP/REST    ┌──────────────────┐    Databricks   ┌─────────────────┐
│  Dash Frontend  │ ──────────────► │ FastAPI Backend  │ ──── Genie ────► │   Databricks    │
│   (Port 8050)   │                 │   (Port 8000)    │      APIs       │   Workspace     │
└─────────────────┘                 └──────────────────┘                 └─────────────────┘
```

## 📁 Project Structure

```
databricks-apps/
├── backend/                    # FastAPI backend
│   ├── main.py                # FastAPI application
│   ├── services/
│   │   ├── databricks_service.py  # Databricks Genie integration
│   │   └── __init__.py
│   └── __init__.py
├── frontend/                   # Dash frontend
│   ├── app.py                 # Dash application
│   └── __init__.py
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── run_app.py                # Main application runner
├── run_backend.py            # Backend-only runner
├── run_frontend.py           # Frontend-only runner
└── README.md                 # This file
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Databricks

Set up your environment variables or update `config.py`:

```bash
export DATABRICKS_HOST="https://your-workspace.cloud.databricks.com"
export DATABRICKS_TOKEN="your_access_token_here"
export DATABRICKS_GENIE_SPACE_ID="your_genie_space_id_here"
```

### 3. Run the Application

**Option A: Run everything (recommended)**
```bash
python run_app.py
```

**Option B: Run services separately**
```bash
# Terminal 1 - Backend
python run_backend.py

# Terminal 2 - Frontend
python run_frontend.py
```

### 4. Access the Application

- **Frontend**: http://localhost:8050
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABRICKS_HOST` | Your Databricks workspace URL | Required |
| `DATABRICKS_TOKEN` | Databricks personal access token | Required |
| `DATABRICKS_GENIE_SPACE_ID` | Genie space ID for conversations | Required |
| `FASTAPI_HOST` | FastAPI server host | 127.0.0.1 |
| `FASTAPI_PORT` | FastAPI server port | 8000 |
| `DASH_HOST` | Dash server host | 127.0.0.1 |
| `DASH_PORT` | Dash server port | 8050 |
| `SECRET_KEY` | Security key for sessions | Change in production |

### Getting Databricks Credentials

1. **Databricks Host**: Your workspace URL (e.g., `https://your-workspace.cloud.databricks.com`)
2. **Access Token**: 
   - Go to Databricks workspace → User Settings → Access Tokens
   - Generate new token with appropriate permissions
3. **Genie Space ID**: 
   - Navigate to your Genie space in Databricks
   - Copy the space ID from the URL

## 🎯 Usage

### Chat Interface

1. **Send Messages**: Type in the input box and press Enter or click Send
2. **New Conversation**: Click "New Chat" to start fresh
3. **Export Chat**: Download conversation history
4. **Connection Status**: Monitor Databricks connectivity in the top-right badge

### API Endpoints

The FastAPI backend provides several endpoints:

- `GET /` - API information
- `GET /health` - Health check and connection status
- `POST /api/v1/chat` - Send chat messages
- `GET /api/v1/conversations` - Get conversation list
- `DELETE /api/v1/conversations/{id}` - Delete conversation

### Example API Usage

```python
import requests

# Send a chat message
response = requests.post("http://localhost:8000/api/v1/chat", json={
    "message": "What tables are in my workspace?",
    "conversation_id": "optional-conversation-id"
})

print(response.json())
```

## 🔧 Development

### Adding New Features

1. **Backend**: Add new endpoints in `backend/main.py`
2. **Frontend**: Modify the Dash layout in `frontend/app.py`
3. **Databricks Integration**: Extend `backend/services/databricks_service.py`

### Running in Development Mode

```bash
# Enable debug mode for auto-reload
export FASTAPI_DEBUG=true
export DASH_DEBUG=true

python run_app.py
```

### Testing the API

FastAPI automatically generates interactive documentation:
- Open http://localhost:8000/docs
- Test endpoints directly in the browser

## 🐳 Production Deployment

### Docker Deployment (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000 8050

CMD ["python", "run_app.py"]
```

### Environment Setup

```bash
# Production environment variables
export FASTAPI_DEBUG=false
export DASH_DEBUG=false
export SECRET_KEY="your-secure-secret-key-here"
```

## 📊 Monitoring

### Health Checks

The application includes built-in health monitoring:

- **Backend Health**: `GET /health`
- **Databricks Connection**: Tested every 10 seconds
- **Frontend Status**: Real-time connection badge

### Logs

Both services log important events:

```bash
# View logs when running with run_app.py
# Logs are prefixed with [BACKEND] or [FRONTEND]
```

## 🛠️ Troubleshooting

### Common Issues

1. **Connection Failed**: 
   - Check Databricks credentials
   - Verify network connectivity
   - Ensure token has proper permissions

2. **Module Not Found**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Port Already in Use**:
   ```bash
   # Change ports in config.py or environment variables
   export FASTAPI_PORT=8001
   export DASH_PORT=8051
   ```

4. **CORS Issues**:
   - Backend CORS is configured for development
   - Update CORS settings in `backend/main.py` for production

### Debug Mode

Enable detailed logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Performance

### Optimization Tips

1. **Production Settings**:
   - Set `FASTAPI_DEBUG=false`
   - Set `DASH_DEBUG=false`
   - Use a production WSGI server like Gunicorn

2. **Caching**:
   - Implement Redis for conversation storage
   - Cache Databricks API responses

3. **Scaling**:
   - Run multiple FastAPI workers
   - Use a reverse proxy (nginx)
   - Implement load balancing

## 🚀 Deployment to Databricks

This application can be deployed directly to your Databricks workspace using **Databricks Apps**.

### Quick Deployment

1. **Package the application:**
   ```bash
   ./deploy.sh package
   ```

2. **Deploy to Databricks:**
   ```bash
   ./deploy.sh deploy
   ```

Or do both in one command:
```bash
./deploy.sh all
```

### Detailed Instructions

For comprehensive deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

**Key Steps:**
1. Install Databricks CLI
2. Configure authentication
3. Set your Genie Space ID
4. Deploy using CLI or workspace UI
5. Configure permissions

**Required Environment Variables in Databricks:**
- `DATABRICKS_GENIE_SPACE_ID` - Your Genie Space ID (required)
- Host and token are automatically provided by Databricks

Once deployed, your app will be available at:
```
https://your-workspace.cloud.databricks.com/apps/databricks-genie-chatbot
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:

1. Check the troubleshooting section
2. Review the API documentation at `/docs`
3. Check Databricks workspace connectivity
4. Verify environment configuration

## 🔮 Future Enhancements

- [ ] User authentication and authorization
- [ ] Persistent conversation storage (Database)
- [ ] File upload and analysis capabilities
- [ ] Multi-language support
- [ ] Custom themes and UI customization
- [ ] Advanced analytics and reporting
- [ ] Integration with other Databricks services
- [ ] WebSocket support for real-time features

---

**Happy Chatting with Databricks! 🚀**
