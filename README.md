# FieldSense - AI-Powered Troubleshooting Assistant Library

A Python library for building AI-powered troubleshooting assistants using RAG (Retrieval-Augmented Generation). This library provides a flexible, provider-agnostic framework for creating intelligent assistants that can help field technicians resolve issues quickly and accurately.

## Features

- 🤖 **Provider-Agnostic**: Works with any LLM and vector store backend
- 🔍 **RAG-Powered**: Retrieval-Augmented Generation for accurate, context-aware responses
- 🔌 **Extensible**: Easy to add custom backends for different providers
- 📦 **Library-First**: Designed as a reusable library, not just an API
- 🚀 **Production-Ready**: Includes session management, feedback collection, and analytics
- 🛡️ **Type-Safe**: Full Pydantic validation and type hints

## Installation

```bash
pip install -e .
```

Or install with optional FastAPI dependencies:

```bash
pip install -e ".[api]"
```

## Quick Start

```python
import asyncio
from fieldsense import TroubleshootingAssistant, RAGEngine, TechnicianQuery
from fieldsense.backends.openai_backend import OpenAILLMBackend, OpenAIEmbeddingBackend

async def main():
    # Initialize backends
    llm_backend = OpenAILLMBackend(model="gpt-4o-mini")
    vector_store_backend = OpenAIEmbeddingBackend()
    
    # Add documents to vector store
    vector_store_backend.add_documents([
        {
            "content": "When troubleshooting generator issues, check the circuit breaker first.",
            "source": "Generator Manual Section 4.2",
            "metadata": {"chapter": "Electrical Systems"}
        }
    ])
    
    # Initialize RAG engine
    rag_engine = RAGEngine(
        llm_backend=llm_backend,
        vector_store_backend=vector_store_backend
    )
    
    # Initialize assistant
    assistant = TroubleshootingAssistant(rag_engine=rag_engine)
    
    # Process a query
    query = TechnicianQuery(
        query_text="Generator showing error E-301, what should I check?",
        technician_id="tech_001"
    )
    
    response = await assistant.process_query(query)
    print(response.response_text)

asyncio.run(main())
```

## Project Structure

```
fieldsense/
├── fieldsense/          # Main package
│   ├── core/                 # Core library functionality
│   │   ├── models.py         # Data models (Pydantic)
│   │   ├── rag.py            # RAG engine
│   │   └── assistant.py      # Main assistant class
│   ├── backends/             # Backend implementations
│   │   ├── base.py           # Abstract base classes
│   │   └── openai_backend.py # OpenAI implementation
│   └── api/                  # Optional FastAPI app
│       └── app.py            # FastAPI application
├── examples/                 # Usage examples
│   ├── basic_usage.py
│   └── run_api.py
├── tests/                    # Test suite
├── pyproject.toml           # Package configuration
└── README.md                # This file
```

## Core Concepts

### TroubleshootingAssistant

The main class that orchestrates query processing, session management, and response generation.

```python
from fieldsense import TroubleshootingAssistant

assistant = TroubleshootingAssistant(rag_engine=rag_engine)

# Process a query
response = await assistant.process_query(query)

# Manage sessions
session = assistant.get_session(session_id)
sessions = assistant.list_sessions(technician_id="tech_001")
```

### RAGEngine

Combines retrieval and generation to provide context-aware responses.

```python
from fieldsense import RAGEngine

rag_engine = RAGEngine(
    llm_backend=llm_backend,
    vector_store_backend=vector_store_backend,
    max_retrieval_results=5
)

response_text, documents = await rag_engine.query("How do I fix error E-301?")
```

### Backends

Abstract interfaces for LLM and vector store providers. Implement your own or use provided backends.

#### LLMBackend

```python
from fieldsense.backends.base import LLMBackend

class CustomLLMBackend(LLMBackend):
    async def generate(self, prompt: str, **kwargs) -> str:
        # Your implementation
        pass
    
    async def check_health(self) -> dict:
        # Your implementation
        pass
```

#### VectorStoreBackend

```python
from fieldsense.backends.base import VectorStoreBackend

class CustomVectorStoreBackend(VectorStoreBackend):
    async def search(self, query: str, num_results: int = 5) -> List[RetrievedDocument]:
        # Your implementation
        pass
    
    async def get_embeddings(self, text: str) -> List[float]:
        # Your implementation
        pass
```

## Data Models

All data models use Pydantic for validation:

- `TechnicianQuery`: Input query from technician
- `AIResponse`: Generated response with metadata
- `TroubleshootingSession`: Session tracking
- `RetrievedDocument`: Document from knowledge base
- `FeedbackRequest`: User feedback

## FastAPI Example

The library includes an optional FastAPI application:

```bash
# Install API dependencies
pip install -r requirements-api.txt

# Run the API
python examples/run_api.py
```

Or use the API module directly:

```python
from firsttime_right.api.app import app
import uvicorn

uvicorn.run(app, host="0.0.0.0", port=8000)
```

## Configuration

### Environment Variables

```bash
# OpenAI (for default backend)
export OPENAI_API_KEY=your-api-key-here
```

### Custom Backends

You can implement custom backends for:
- Anthropic Claude
- Google Gemini
- Local LLMs (Ollama, etc.)
- Vector databases (Pinecone, Weaviate, Qdrant, etc.)

## Examples

See the `examples/` directory for:
- Basic library usage
- FastAPI application
- Custom backend implementation

## Development

```bash
# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Format code
black firsttime_right/

# Lint code
ruff check firsttime_right/
```

## Architecture

```
┌─────────────────────┐
│  Technician Query   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Troubleshooting     │
│ Assistant           │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│    RAG Engine       │
│  ┌───────────────┐  │
│  │  Vector Store │  │
│  │  (Retrieval)  │  │
│  └───────────────┘  │
│  ┌───────────────┐  │
│  │  LLM Backend  │  │
│  │ (Generation)  │  │
│  └───────────────┘  │
└─────────────────────┘
           │
           ▼
┌─────────────────────┐
│   AI Response       │
└─────────────────────┘
```

## Deployment

### GitHub Pages (Frontend)

You can host the static frontend on GitHub Pages:

1. The frontend is in the `docs/` folder
2. Enable GitHub Pages in your repo settings (source: `/docs`)
3. Host the API separately (see below)

### API Hosting (No Docker Required)

The API can be hosted on free platforms without Docker:

- **Railway** (Recommended): Just connect your GitHub repo, add `OPENAI_API_KEY`, and deploy
- **Render**: Connect repo, set build/start commands, add env vars
- **Fly.io**: Run `fly launch` and deploy

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed instructions.

**Note**: Docker is optional. The library and API work fine without it.

## License

MIT License

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

## Changelog

### 1.0.0 (2025-03-24)

- Initial release
- Core library functionality
- OpenAI backend implementation
- FastAPI example application
- Session management
- Feedback collection
