# AI Talent Casting System

An intelligent casting platform powered by OpenAI GPT models that automates script analysis, talent matching, and video audition evaluation for film and television production.

## Features

### Script Analysis
- Automated script parsing and character role extraction
- AI-powered analysis of character requirements and importance
- Support for multiple script formats (PDF, TXT)

### AI Talent Matching
- Multi-vector embedding search using ChromaDB
- Semantic matching based on 4 key dimensions:
  - Skills & abilities
  - Demographics
  - Physical attributes
  - Experience & background
- Intelligent ranking with detailed match reasoning

### Video Audition Analysis
- Automated performance evaluation
- Technical skills assessment (camera awareness, movement)
- Emotional range analysis
- Character fit scoring
- Director notes generation

### Comprehensive Reporting
- Complete casting reports with all candidates and analysis
- Per-script isolation to prevent cross-contamination
- Video analysis integration
- Diversity metrics tracking

## Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **OpenAI GPT-4o** - Script analysis and candidate evaluation
- **OpenAI GPT-4o-mini** - Quick candidate screening
- **ChromaDB** - Vector database for semantic search
- **LangGraph** - Agent orchestration framework

### Frontend
- **React 18** with TypeScript
- **Material-UI (MUI)** - Component library
- **Axios** - API communication
- **React Router** - Navigation

### Storage
- **File-based JSON storage** - No database server required!
- **ChromaDB** - File-based vector embeddings
- Zero database configuration

## Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))

### 1. Clone & Setup

```bash
git clone https://github.com/yourusername/talent-casting.git
cd talent-casting

# Install Python dependencies
pip install -r requirements.txt

# Install frontend dependencies
cd frontend
npm install
cd ..
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

### 3. Generate Embeddings

```bash
# This generates multi-vector embeddings for the talent database
# Takes 25-40 minutes, costs ~$0.50-$1.00
python3 utils/reload_multivector_embeddings.py

# Or run in background:
nohup python3 utils/reload_multivector_embeddings.py > embedding_generation.log 2>&1 &
```

### 4. Start the Application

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

Visit:
- Frontend: http://localhost:3000
- Backend API docs: http://localhost:8000/docs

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
│   ├── chroma_db/          # Vector embeddings (generated)
│   ├── storage/            # JSON file storage (generated)
│   │   ├── projects/
│   │   ├── scripts/
│   │   ├── roles/
│   │   ├── candidates/
│   │   ├── videos/
│   │   └── reports/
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
├── .gitignore              # Git ignore rules
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## API Endpoints

### Scripts
- `POST /api/v1/scripts/analyze` - Analyze a script and extract roles
- `GET /api/v1/scripts/{script_id}` - Get script details
- `GET /api/v1/scripts/{script_id}/roles` - Get roles for a script

### Talent Matching
- `POST /api/v1/talent/match` - Match talent to script roles
- `GET /api/v1/talent/search` - Search talent by criteria
- `POST /api/v1/talent/shortlist` - Add candidate to shortlist

### Video Analysis
- `POST /api/v1/videos/analyze` - Analyze candidate audition video
- `POST /api/v1/videos/analyze-shortlisted` - Batch analyze shortlisted candidates
- `GET /api/v1/videos/task/{task_id}` - Get analysis task status

### Reports
- `GET /api/v1/reports/` - List all project reports
- `GET /api/v1/reports/project-complete/{project_id}` - Get complete project report
- `GET /api/v1/reports/video-analysis/{project_id}` - Get video analysis results

## How It Works

### 1. Script Analysis Pipeline
```
User uploads script
       ↓
GPT-4o analyzes content
       ↓
Extracts characters, requirements, importance
       ↓
Saves as structured data
```

### 2. Talent Matching Pipeline
```
Role requirements extracted
       ↓
Generate embedding for role
       ↓
ChromaDB vector search (4 dimensions)
       ↓
GPT-4o-mini evaluates top candidates
       ↓
Returns ranked matches with reasoning
```

### 3. Video Analysis Pipeline
```
Upload audition video
       ↓
GPT-4o with vision analyzes performance
       ↓
Evaluates: acting, emotion, technical skills, character fit
       ↓
Generates scores and director notes
```

## Multi-Vector Embeddings

The system uses a sophisticated multi-vector approach for talent matching:

- **Skills Vector**: Acting abilities, special skills, languages
- **Demographics Vector**: Age, gender, ethnicity
- **Physical Vector**: Height, build, appearance traits
- **Experience Vector**: Training, notable roles, industry experience

This approach provides more nuanced and accurate matching compared to single-vector systems.

## Data Storage

### Zero Database Setup
No PostgreSQL or other database server required! The system uses:

1. **JSON Files** (`data/storage/`) - All metadata
2. **ChromaDB** (`data/chroma_db/`) - Vector embeddings (file-based)

### Backup & Restore
```bash
# Backup
cp -r data/storage data/storage_backup
cp -r data/chroma_db data/chroma_db_backup

# Restore
cp -r data/storage_backup data/storage
cp -r data/chroma_db_backup data/chroma_db
```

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

## Development

### Backend Development
```bash
# Run with auto-reload
python3 -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# View API docs
open http://localhost:8000/docs
```

### Frontend Development
```bash
cd frontend
npm start
# Runs on http://localhost:3000
```

### Testing
```bash
# Verify setup
python3 verify_setup.py

# Test API endpoints
curl http://localhost:8000/
```

## Costs

### Embedding Generation
- One-time cost: ~$0.50-$1.00
- Time: 25-40 minutes
- Creates embeddings for ~3,000 talent profiles

### Per Request
- Script analysis: ~$0.05-0.15 per script
- Talent matching: ~$0.02-0.05 per role
- Video analysis: ~$0.03-0.08 per video

## Troubleshooting

### "No candidates found"
→ Generate embeddings: `python3 utils/reload_multivector_embeddings.py`

### "OPENAI_API_KEY not found"
→ Make sure you created `.env` and added your key

### "Port 8000 already in use"
→ Kill existing process: `kill -9 $(lsof -ti:8000)`

### Frontend can't connect to backend
→ Check CORS settings in `backend/main.py`
→ Verify backend is running on port 8000

### Video analysis not showing
→ Ensure videos have `script_id` field
→ Check browser console for errors

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with OpenAI GPT-4o and GPT-4o-mini
- Uses ChromaDB for vector search
- Powered by FastAPI and React
- LangGraph for agent orchestration

## Support

For issues and questions:
- Check the Troubleshooting section above
- Review API documentation at http://localhost:8000/docs
- Open an issue on GitHub

---

Made for the film and television industry
