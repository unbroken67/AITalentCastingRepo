# TalentScout AI - Intelligent Casting Platform

An AI-powered talent casting platform that revolutionizes the casting process by combining script analysis, semantic talent matching, and video audition analysis to help casting directors find the perfect talent for every role.

## Overview

**TalentScout AI** automates and enhances the traditional casting workflow with:

- **Intelligent Script Analysis** - Extract character roles with demographics and requirements
- **Semantic Talent Matching** - Vector search across talent profiles with AI ranking
- **Video Audition Analysis** - AI-powered performance evaluation and feedback
- **Comprehensive Reporting** - Detailed casting reports with diversity analytics
- **Modern UI** - Responsive React interface with real-time updates

## Tech Stack

### Frontend
- **React 19** with TypeScript
- **Material-UI (MUI) v7** - Component library
- **TanStack Query** - Data fetching and caching
- **Vite 7** - Fast build tool
- **Axios** - API communication

### Backend
- **FastAPI** - High-performance Python API
- **LangGraph** - Agent orchestration framework
- **OpenAI GPT-4o** - Script analysis and evaluation
- **ChromaDB** - Vector database for embeddings
- **File-based JSON storage** - No database server required

### AI & ML
- **OpenAI GPT-4o** - Script and video analysis
- **OpenAI GPT-4o-mini** - Quick candidate screening
- **text-embedding-3-large** - Multi-vector embeddings
- **ChromaDB** - Semantic search with cosine similarity

## Prerequisites

- **Python 3.9+**
- **Node.js 16+** and npm
- **OpenAI API key** ([Get one here](https://platform.openai.com/api-keys))

## Quick Start

### 1. Clone the Repository

```bash
git clone <repository-url>
cd TalentScouting/talent-casting
```

### 2. Environment Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

### 3. Install Dependencies

**Backend:**
```bash
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
cd ..
```

### 4. Generate Embeddings

```bash
# This creates multi-vector embeddings for the talent database
# Takes 25-40 minutes, costs ~$0.50-$1.00
python3 utils/reload_multivector_embeddings.py

# Or run in background:
nohup python3 utils/reload_multivector_embeddings.py > embedding_generation.log 2>&1 &

# Monitor progress:
tail -f embedding_generation.log
```

### 5. Start the Application

**Backend:**
```bash
./start_backend.sh

# Or manually:
python3 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**
```bash
cd frontend
npm start
```

**Access the application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## Project Structure

```
talent-casting/
├── agent/                    # LangGraph agents
│   ├── tools/               # Agent tools (video analyzer, etc.)
│   └── workflow.py          # Main agent workflow
├── backend/                 # FastAPI backend
│   ├── routers/            # API endpoints
│   │   ├── scripts.py      # Script analysis
│   │   ├── talent.py       # Talent matching
│   │   ├── videos.py       # Video analysis
│   │   └── reports.py      # Reporting
│   ├── services/           # Business logic
│   └── main.py             # App entry point
├── data/                    # Data storage
│   ├── auditions/          # Video files
│   ├── chroma_db/          # Vector embeddings (auto-generated)
│   ├── storage/            # JSON file storage (auto-generated)
│   └── talent_profiles/    # Actor profiles CSV
├── database/                # Storage layer
│   └── file_storage.py     # File-based storage manager
├── frontend/                # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   └── types/          # TypeScript types
│   └── package.json
├── utils/                   # Utility scripts
│   └── reload_multivector_embeddings.py
├── .env.example            # Environment template
├── requirements.txt        # Python dependencies
└── README.md
```

## How to Use

### 1. Upload a Script
- Navigate to the main interface
- Click "Upload Script" or drag and drop
- Supported formats: TXT, PDF, DOCX
- Wait for AI analysis to complete

### 2. Match Talent
- View extracted roles from the script
- System automatically matches talent from the database
- Review top candidates with match scores and reasoning
- Add candidates to shortlist

### 3. Analyze Videos
- Select shortlisted candidates for a role
- Click "Analyze Videos" to start batch analysis
- AI evaluates performance, emotion, technical skills, and character fit
- View detailed analysis with scores and director notes

### 4. View Reports
- Navigate to Reports page
- Select a project to view complete casting report
- See all roles, candidates, and video analysis
- Track diversity metrics and completion rate

## Key Features

### Multi-Vector Embeddings
The system uses 4 specialized embeddings for nuanced talent matching:
- **Skills Vector** - Acting abilities, special skills, languages
- **Demographics Vector** - Age, gender, ethnicity
- **Physical Vector** - Height, build, appearance traits
- **Experience Vector** - Training, notable roles, background

### Video Analysis
AI-powered evaluation includes:
- Acting skills assessment
- Emotional range analysis
- Technical skills (camera awareness, movement)
- Character fit scoring
- Director notes and recommendations
- Overall scoring and ranking

### File-Based Storage
No database server required:
- **JSON Files** (`data/storage/`) - All metadata
- **ChromaDB** (`data/chroma_db/`) - Vector embeddings
- Easy backup and restore
- Human-readable data format

## API Endpoints

### Scripts
- `POST /api/v1/scripts/analyze` - Analyze script and extract roles
- `GET /api/v1/scripts/{script_id}` - Get script details
- `GET /api/v1/scripts/{script_id}/roles` - Get roles

### Talent Matching
- `POST /api/v1/talent/match` - Match talent to roles
- `GET /api/v1/talent/search` - Search talent
- `POST /api/v1/talent/shortlist` - Add to shortlist

### Video Analysis
- `POST /api/v1/videos/analyze` - Analyze audition video
- `POST /api/v1/videos/analyze-shortlisted` - Batch analyze
- `GET /api/v1/videos/task/{task_id}` - Get task status

### Reports
- `GET /api/v1/reports/` - List all reports
- `GET /api/v1/reports/project-complete/{project_id}` - Get complete report

## Configuration

Key environment variables in `.env`:

```bash
# OpenAI Configuration
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o
OPENAI_EMBEDDING_MODEL=text-embedding-3-large

# ChromaDB Configuration
CHROMA_COLLECTION=talent_profiles_multivector
USE_MULTIVECTOR=true

# API Configuration
BACKEND_URL=http://localhost:8000
```

## Costs

### One-Time Setup
- Embedding generation: ~$0.50-$1.00 (25-40 minutes)

### Per Request
- Script analysis: ~$0.05-0.15 per script
- Talent matching: ~$0.02-0.05 per role
- Video analysis: ~$0.03-0.08 per video

## Troubleshooting

### "No candidates found"
```bash
# Generate embeddings first
python3 utils/reload_multivector_embeddings.py
```

### "OPENAI_API_KEY not found"
```bash
# Make sure .env file exists with your API key
cp .env.example .env
# Edit .env and add: OPENAI_API_KEY=sk-your-key-here
```

### "Port already in use"
```bash
# Kill process on port 8000
kill -9 $(lsof -ti:8000)

# Kill process on port 3000
kill -9 $(lsof -ti:3000)
```

### Frontend can't connect to backend
- Verify backend is running on port 8000
- Check CORS settings in `backend/main.py`
- Ensure `BACKEND_URL` is correct in frontend `.env`

### Video analysis not showing
- Ensure videos have `script_id` field
- Check browser console for errors
- Verify video files exist in `data/auditions/`

## Backup & Restore

### Backup
```bash
# Backup all data
cp -r data/storage data/storage_backup
cp -r data/chroma_db data/chroma_db_backup
```

### Restore
```bash
# Restore from backup
cp -r data/storage_backup data/storage
cp -r data/chroma_db_backup data/chroma_db
```

## Additional Documentation

- **[START_HERE.md](talent-casting/START_HERE.md)** - Quick start guide
- **[ZERO_DATABASE_SETUP.md](talent-casting/ZERO_DATABASE_SETUP.md)** - File storage details
- **[MIGRATION_TO_GPT.md](talent-casting/MIGRATION_TO_GPT.md)** - OpenAI migration info
- **[TROUBLESHOOTING.md](talent-casting/TROUBLESHOOTING.md)** - Common issues
- **[NEXT_STEPS.md](talent-casting/NEXT_STEPS.md)** - Advanced usage

## License

MIT License - see LICENSE file for details

## Acknowledgments

Built with:
- OpenAI GPT-4o and GPT-4o-mini
- ChromaDB for vector search
- FastAPI and React
- LangGraph for agent orchestration
- Material-UI for components

---

Made for the film and television industry
