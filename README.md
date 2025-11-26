# SEO Writer Agent API

An AI-powered API for generating SEO-optimized blog content using SerpAPI for search insights and OpenAI for content generation.

## Architecture

```
backend/
├── api/                    # API layer
│   ├── routes/            # Route handlers
│   │   └── generate.py    # Blog generation endpoints
│   ├── dependencies.py    # Dependency injection
│   └── middleware.py      # Request/response middleware
├── core/                  # Core infrastructure
│   ├── config.py         # Configuration management
│   ├── exceptions.py     # Custom exceptions
│   └── logging.py        # Logging utilities
├── models/               # Data models
│   ├── domain.py        # Domain entities
│   ├── requests.py      # Request models
│   └── responses.py     # Response models
├── services/            # Business logic
│   ├── serp_service.py      # SERP API integration
│   ├── llm_service.py       # LLM integration
│   ├── context_service.py   # Context preparation
│   ├── blog_service.py      # Blog generation orchestration
│   └── prompt_builder.py    # Prompt construction
├── utils/               # Utilities
│   ├── merge.py        # Settings merge logic
│   └── validators.py   # Validation utilities
├── app.py              # Application entry point
├── requirements.txt    # Python dependencies
└── .env.example       # Environment variables template

frontend/
├── src/
│   ├── components/          # Reusable components
│   │   ├── IterationSidebar.tsx
│   │   └── JobSettingsForm.tsx
│   ├── pages/               # Page components
│   │   ├── JobListPage.tsx
│   │   ├── JobDetailPage.tsx
│   │   └── BlogPreviewPage.tsx
│   ├── services/            # API client
│   │   └── api.ts
│   ├── types/               # TypeScript types
│   │   └── api.ts
│   ├── utils/               # Utility functions
│   │   └── status.ts
│   ├── App.tsx              # Main app with routing
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── index.html               # HTML template
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## Features

- **SEO-Optimized Content**: Generates blog posts optimized for search engines
- **SERP Analysis**: Analyzes top search results to understand content gaps
- **Smart Context**: Automatically infers tone, style, and audience from search data
- **Flexible Configuration**: Customizable generation settings, brand voice, and SEO parameters
- **Error Handling**: Comprehensive error handling with structured logging
- **Type Safety**: Full type hints and Pydantic validation

## Installation

1. **Clone the repository**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

## Configuration

Required environment variables:

- `SERPAPI_KEY`: Your SerpAPI key (get from https://serpapi.com)
- `OPENAI_API_KEY`: Your OpenAI API key (get from https://platform.openai.com)
- `REDIS_HOST`: Your redis instance url. Default is localhost. 

Optional configuration (see `.env.example` for defaults):
- LLM settings (provider, model, temperatures)
- SERP settings (result count, pagination)
- Content limits (topics, keywords, links)
- API settings (timeout, logging)

## Usage

### Start the server

```bash
uvicorn app:app --reload --port 8000
```

Or run directly:
```bash
python app.py
```

### Start Celery

```bash
# 1. Start Celery Worker (separate terminal)
celery -A core.celery_app worker --loglevel=info --pool=solo

# 2. (Optional) Start Flower monitoring
celery -A core.celery_app flower --port=5555
```


## Frontend Setup

Open a new terminal and and run following commands.

```bash
cd frontend
npm install
```

### Development

```bash
npm run dev
```

Frontend runs at: **http://localhost:3000**

### Build for Production

```bash
npm run build
```

Output in `dist/` folder.

### Preview Production Build

```bash
npm run preview
```

## Development

### Code Structure

- **Services**: Business logic is encapsulated in service classes
- **Dependency Injection**: Services are injected via FastAPI dependencies
- **Error Handling**: Custom exceptions with structured error responses
- **Logging**: Structured logging with context
- **Type Safety**: Full type hints and Pydantic models

### Key Components

1. **SerpService**: Fetches and normalizes search results from SerpAPI
2. **LLMService**: Handles all LLM interactions with error handling
3. **ContextService**: Prepares context by analyzing SERP data
4. **BlogService**: Orchestrates the blog generation process
5. **PromptBuilder**: Constructs comprehensive prompts for the LLM
6. **ScoringService**: Score the final blog given html content. 

### Error Handling

All external API calls are wrapped with proper error handling:
- SerpAPI errors → `SerpAPIError`
- LLM errors → `LLMError`
- Parsing errors → `ParsingError`
- Validation errors → `ValidationError`

Errors are logged and returned as structured JSON responses.

## Logging

Log level can be configured via `LOG_LEVEL` environment variable.


## Troubleshooting

### Common Issues

1. **Missing API Keys**
   - Ensure `SERPAPI_KEY` and `OPENAI_API_KEY` are set in `.env`

2. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version (3.10+ recommended)
