# TalentScout AI - FastAPI Backend

AI-powered talent casting and scouting backend API.

## 🚀 Quick Start

### Start the Backend Server

```bash
cd backend
python main.py
```

Or use the start script:
```bash
chmod +x start.sh
./start.sh
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 📡 API Endpoints

### Scripts
- `POST /api/v1/scripts/analyze` - Upload and analyze script
- `GET /api/v1/scripts/{script_id}` - Get script details
- `GET /api/v1/scripts` - List all scripts

### Talent
- `POST /api/v1/talent/match` - Match talent to roles
- `GET /api/v1/talent/search` - Search talent database
- `GET /api/v1/talent/{role_id}/candidates` - Get candidates for role
- `PATCH /api/v1/talent/{candidate_id}/shortlist` - Toggle shortlist

### Videos
- `POST /api/v1/videos/upload` - Upload audition video
- `GET /api/v1/videos/{audition_id}` - Get audition analysis
- `GET /api/v1/videos/candidate/{candidate_id}` - Get candidate auditions

### Reports
- `POST /api/v1/reports/generate` - Generate casting report
- `GET /api/v1/reports/{report_id}` - Get report by ID
- `GET /api/v1/reports` - List all reports

### Dashboard
- `GET /api/v1/dashboard/stats` - Get dashboard statistics
- `GET /api/v1/dashboard/projects/{project_id}/stats` - Get project stats

## 🧪 Testing with cURL

### Analyze a Script
```bash
curl -X POST "http://localhost:8000/api/v1/scripts/analyze" \
  -F "file=@sample_script.txt" \
  -F "project_name=Shadow Protocol"
```

### Search Talent
```bash
curl "http://localhost:8000/api/v1/talent/search?query=martial%20arts&limit=10"
```

### Get Dashboard Stats
```bash
curl "http://localhost:8000/api/v1/dashboard/stats"
```

## 🏗️ Architecture

```
backend/
├── main.py              # FastAPI app and configuration
├── routers/             # API route handlers
│   ├── scripts.py       # Script analysis endpoints
│   ├── talent.py        # Talent matching endpoints
│   ├── videos.py        # Video analysis endpoints
│   ├── reports.py       # Report generation endpoints
│   └── dashboard.py     # Dashboard statistics
└── services/            # Business logic (future)
```

## 🔧 Configuration

The backend uses:
- **Database**: PostgreSQL (localhost:5432)
- **Vector DB**: ChromaDB (local storage)
- **LLM Gateway**: http://localhost:4000
- **API Key**: sk-TE5BPNfSh4IOCNpW3I5EDQ

## 📝 Development

### Add a New Endpoint

1. Create route in appropriate router file
2. Import necessary tools from `agent/tools/`
3. Add database operations if needed
4. Return structured JSON response

### Enable CORS for New Origins

Edit `main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://your-origin:port"],
    ...
)
```

## 🐛 Debugging

### Check Logs
The backend prints detailed logs to stdout. Look for:
- `📝 Analyzing script...`
- `🎯 Matching talent...`
- `✅ Saved to database`
- `❌ Error:...`

### Common Issues

**Port Already in Use**:
```bash
lsof -ti:8000 | xargs kill -9
```

**Database Connection Error**:
- Ensure PostgreSQL is running
- Check credentials in `database/connection.py`

**Import Errors**:
- Make sure you're in the talent-casting directory
- Check `sys.path` modifications in routers

## 📚 Learn More

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [Interactive API Docs](http://localhost:8000/docs)
