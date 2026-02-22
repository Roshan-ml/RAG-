# 🔥 RAG Production - PDF Q&A Application

A production-ready Retrieval-Augmented Generation (RAG) web application that allows users to upload PDF documents and ask questions about them using AI.

## 🎯 Features

- **PDF Processing**: Upload multiple PDFs with automatic text extraction and chunking
- **AI-Powered Q&A**: Ask questions and get accurate answers from your documents
- **Streaming Responses**: Real-time streaming of AI responses using Server-Sent Events (SSE)
- **Multi-User Isolation**: Each session has isolated document storage using Pinecone namespaces
- **Production Ready**: Containerized with Docker, deployed on Render with Gunicorn

## 🏗 Architecture

```
Browser
   ↓
Render
   ↓
Gunicorn
   ↓
Flask
   ↓
LangChain RAG Pipeline
   ↓
Pinecone (namespace=session_id)
   ↓
Groq LLM
```

## 🛠 Technology Stack

- **LLM**: Groq (llama3-8b-8192)
- **Framework**: Flask 3.1.1
- **Orchestration**: LangChain 0.3.26 ecosystem
- **Embeddings**: sentence-transformers 4.1.0 (all-MiniLM-L6-v2)
- **Vector Database**: Pinecone (serverless)
- **Deployment**: Render
- **Containerization**: Docker
- **Server**: Gunicorn
- **Python**: 3.11

## 📋 Prerequisites

- Python 3.11
- Docker (for containerized deployment)
- Groq API Key ([Get it here](https://console.groq.com))
- Pinecone API Key ([Get it here](https://www.pinecone.io))

## 🚀 Local Setup

### 1. Clone and Navigate

```bash
cd rag-production
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Edit `.env`:

```env
GROQ_API_KEY=your_groq_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENV=us-east-1  # Your Pinecone region
PINECONE_INDEX_NAME=rag-production
SECRET_KEY=your_secret_key_here
LOG_LEVEL=INFO
FLASK_ENV=production
```

### 5. Run Locally

```bash
python wsgi.py
```

Visit `http://localhost:5000`

## 🐳 Docker Deployment

### Build Docker Image

```bash
docker build -t rag-production .
```

### Run Docker Container

```bash
docker run -p 10000:10000 --env-file .env rag-production
```

Visit `http://localhost:10000`

## ☁️ Render Deployment

### 1. Prerequisites

- GitHub account
- Render account ([Sign up here](https://render.com))
- Push your code to GitHub

### 2. Create Pinecone Index

Before deploying, create a serverless Pinecone index:

1. Go to [Pinecone Console](https://app.pinecone.io)
2. Create a new index:
   - Name: `rag-production`
   - Dimensions: `384`
   - Metric: `cosine`
   - Region: Choose your preferred region (e.g., `us-east-1`)

### 3. Deploy to Render

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Render will auto-detect the `render.yaml` configuration
5. Add environment variables:
   - `GROQ_API_KEY`
   - `PINECONE_API_KEY`
   - `PINECONE_ENV`
   - `PINECONE_INDEX_NAME`
   - `SECRET_KEY`
   - `FLASK_ENV=production`
   - `LOG_LEVEL=INFO`
6. Click "Create Web Service"

### 4. Monitor Deployment

- Render will build the Docker image and deploy
- Check the logs for any errors
- Health check endpoint: `https://your-app.onrender.com/health`

## 📁 Project Structure

```
rag-production/
│
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── routes.py                # API routes
│   ├── config.py                # Configuration
│   ├── extensions.py            # Singleton instances
│   │
│   ├── services/
│   │   ├── pdf_loader.py        # PDF processing
│   │   ├── embedding_service.py # Embeddings
│   │   ├── pinecone_service.py  # Vector store
│   │   └── rag_service.py       # RAG chain
│   │
│   ├── utils/
│   │   ├── logger.py            # Logging
│   │   └── helpers.py           # Utilities
│   │
│   ├── templates/
│   │   └── index.html           # Frontend
│   │
│   └── static/
│       └── style.css            # Styles
│
├── wsgi.py                      # WSGI entry point
├── requirements.txt             # Dependencies
├── Dockerfile                   # Docker config
├── render.yaml                  # Render config
├── .env.example                 # Env template
├── .dockerignore               # Docker ignore
├── .gitignore                  # Git ignore
└── README.md                   # This file
```

## 🔌 API Endpoints

### `GET /`
Renders the main UI page.

### `POST /upload`
Upload and process PDF files.

**Request**: `multipart/form-data` with `files` field

**Response**:
```json
{
  "success": true,
  "message": "Successfully processed 2 PDF(s)",
  "chunks": 45,
  "session_id": "uuid"
}
```

### `POST /ask`
Ask a question about uploaded documents.

**Request**:
```json
{
  "question": "What is the main topic?"
}
```

**Response**: Server-Sent Events (SSE) stream

### `GET /health`
Health check endpoint.

**Response**:
```json
{
  "status": "ok"
}
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GROQ_API_KEY` | Groq API key | Yes |
| `PINECONE_API_KEY` | Pinecone API key | Yes |
| `PINECONE_ENV` | Pinecone region | Yes |
| `PINECONE_INDEX_NAME` | Pinecone index name | Yes |
| `SECRET_KEY` | Flask secret key | No (default: supersecret) |
| `LOG_LEVEL` | Logging level | No (default: INFO) |
| `FLASK_ENV` | Flask environment | No (default: production) |

### Text Processing

- **Chunk Size**: 1000 characters
- **Chunk Overlap**: 200 characters
- **Max File Size**: 20MB per PDF

### RAG Configuration

- **Embedding Model**: sentence-transformers/all-MiniLM-L6-v2
- **Embedding Dimension**: 384
- **LLM Model**: llama-3.1-8b-instant
- **Temperature**: 0.6
- **Top K Retrieval**: 4 documents

## 🐛 Troubleshooting

### Issue: "Missing required environment variables"

**Solution**: Ensure all required environment variables are set in your `.env` file or Render environment.

### Issue: Pinecone connection errors

**Solution**: 
- Verify your Pinecone API key is correct
- Ensure the index exists with dimension 384
- Check that the region matches your index region

### Issue: Groq API errors

**Solution**:
- Verify your Groq API key is valid
- Check your API rate limits
- Ensure you have access to the llama3-8b instant model

### Issue: Docker build fails

**Solution**:
- Ensure you have sufficient disk space
- Try clearing Docker cache: `docker system prune -a`
- Check that requirements.txt has correct versions

### Issue: Streaming not working

**Solution**:
- Check browser console for errors
- Ensure your reverse proxy (if any) supports SSE
- Verify the `/ask` endpoint returns `text/event-stream`

## 📝 Version Requirements

**CRITICAL**: Do not upgrade or modify these versions:

- flask==3.1.1
- langchain==0.3.26
- langchain-community==0.3.26
- langchain-core==0.3.66
- langchain-pinecone==0.2.8
- langchain-huggingface==0.1.2
- langchain-groq==0.1.4
- sentence-transformers==4.1.0
- pinecone-client==3.2.2

## 🎨 Features in Detail

### Multi-User Isolation

Each user session gets a unique namespace in Pinecone, ensuring complete data isolation between users.

### Streaming Responses

Answers are streamed in real-time using Server-Sent Events (SSE), providing a better user experience.

### Production Safety

- File type validation (PDF only)
- File size limits (20MB max)
- Comprehensive error handling
- Automatic cleanup of temporary files
- Health check endpoint for monitoring

## 📄 License

This project is provided as-is for educational and production use.

## 🤝 Contributing

Contributions are welcome! Please ensure all version requirements are maintained.

## 📧 Support

For issues or questions, please check the troubleshooting section or open an issue.

---

Built with ❤️ using LangChain, Pinecone, and Groq
