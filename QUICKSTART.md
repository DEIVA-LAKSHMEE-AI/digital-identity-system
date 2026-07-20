# Digital Identity System - Quick Start Guide

## 5-Minute Setup

Get the system running in 5 minutes and see intelligent organization in action.

### Prerequisites
- Python 3.8+
- Node.js 16+
- API keys: Claude (Anthropic), OpenAI
- Docker (optional, for services)

### Step 1: Clone & Setup (2 min)

```bash
# Clone repository
git clone https://github.com/yourusername/digital-identity-system.git
cd digital-identity-system

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install anthropic openai fastapi uvicorn python-multipart pydantic

# Install frontend dependencies
cd frontend
npm install
cd ..
```

### Step 2: Configure Environment (1 min)

Create `.env` file in root:

```env
# Backend
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-...
DATABASE_URL=sqlite:///./digital_identity.db
REDIS_URL=redis://localhost:6379
JWT_SECRET=your-secret-key-here

# Frontend
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_API_KEY=test-key
```

### Step 3: Start Services (2 min)

**Terminal 1: Backend**
```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

**Terminal 2: Frontend**
```bash
cd frontend
npm run dev
```

Open **http://localhost:3000** in your browser.

## First Steps

### 1. Upload a Sample Document

The system works best with real documents. Try uploading:
- A certificate PDF (e.g., Coursera certificate)
- A resume or CV
- A project description
- An internship letter

**What happens**:
1. Document is parsed and text extracted
2. Claude API analyzes and categorizes automatically
3. Skills and dates are extracted
4. Embedding is generated for semantic search
5. Within 5-10 seconds: Document appears categorized and searchable

### 2. Try Semantic Search

Once you have 2-3 documents, test natural language search:

- "Show me my Python projects"
- "What certifications do I have?"
- "My data science work"
- "ML-related documents"

The system understands intent, not just keywords!

### 3. Explore Relationships

After uploading 4-5 documents:
- Click "Connections" tab
- See how documents relate to each other
- Hover over relationships to see evidence

Example: Certificate → Skill → Project → Internship

### 4. View Your Timeline

Click "Timeline" tab to see:
- Events chronologically
- Color-coded by category
- Your professional journey visualized

## Core Features Demo

### Automatic Categorization

**Before**:
```
Files scattered:
- Google Drive: "Certificate.pdf"
- Email: "Internship_Report.docx"
- Downloads: "Project_Report.md"
```

**After**:
```
System automatically detects:
✓ Certificate: Python Certification (Coursera)
✓ Internship: ML Internship at Company XYZ
✓ Project: Data Science Portfolio
```

### Smart Skills Extraction

Upload a resume. System extracts:
```json
{
  "technical_skills": ["Python", "SQL", "TensorFlow"],
  "soft_skills": ["Leadership", "Communication"],
  "frameworks": ["React", "Django"],
  "certifications": ["AWS Solutions Architect"]
}
```

All automatic, no manual tagging needed.

### Semantic Relationships

System discovers:
```
Python Certification
  ↓ teaches
Python Skill
  ↓ used in
Data Science Project
  ↓ portfolio item
Resume Achievement
```

This happens through AI analysis, not manual linking!

### Timeline Generation

Automatically creates timeline from document dates:
```
2023-03 → Python Certification
2023-09 → Data Science Club Lead
2024-01 → Started ML Course
2024-06 → ML Internship
2024-08 → AI Portfolio Project
2025-01 → Updated Resume
```

## API Usage

### Python Example

```python
import requests
import json

BASE_URL = "http://localhost:8000/api"
api_key = "test-key"  # From .env

headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# Search example
response = requests.post(
    f"{BASE_URL}/search",
    json={
        "query": "Show me all AI and machine learning projects",
        "limit": 10
    },
    headers=headers
)

results = response.json()
print(f"Found {len(results['results'])} matching documents:")
for doc in results['results']:
    print(f"- {doc['filename']}: {doc['relevance_score']:.1%} match")
```

### JavaScript Example

```javascript
const API_URL = "http://localhost:8000/api";
const apiKey = "test-key";

// Semantic search
async function search(query) {
  const response = await fetch(`${API_URL}/search`, {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${apiKey}`,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      query: query,
      limit: 10
    })
  });
  
  const data = await response.json();
  return data.results;
}

// Usage
const results = await search("Python data science projects");
console.log(`Found ${results.length} documents`);
```

## Architecture Overview

```
┌─────────────────────────────────────────┐
│  Frontend (React)                       │
│  - Upload interface                     │
│  - Search & timeline views              │
│  - Knowledge graph visualization        │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│  Backend API (FastAPI)                  │
│  - Document processing                  │
│  - Search/retrieval                     │
│  - Graph operations                     │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│  AI Processing Layer                    │
│  - Claude API (categorization)          │
│  - OpenAI Embeddings (semantic search)  │
│  - Relationship detection               │
└────────────────┬────────────────────────┘
                 ↓
┌─────────────────────────────────────────┐
│  Storage Layer                          │
│  - PostgreSQL (metadata)                │
│  - Vector DB (embeddings)               │
│  - File storage (originals)             │
│  - Graph DB (relationships)             │
└─────────────────────────────────────────┘
```

## Testing the System

### Test 1: Auto-Categorization
```bash
curl -X POST http://localhost:8000/api/documents/upload \
  -F "file=@certificate.pdf" \
  -F "user_id=test_user" \
  -H "Authorization: Bearer test-key"
```

Response includes:
```json
{
  "category": "Certification",
  "category_confidence": 0.95,
  "skills": ["Python", "Machine Learning"]
}
```

### Test 2: Semantic Search
```bash
curl -X POST http://localhost:8000/api/search \
  -H "Authorization: Bearer test-key" \
  -H "Content-Type: application/json" \
  -d '{"query": "Python machine learning projects"}'
```

### Test 3: Knowledge Graph
```bash
curl http://localhost:8000/api/graph/stats \
  -H "Authorization: Bearer test-key"
```

Shows: Nodes, edges, relationship types, graph density

## Troubleshooting

### Issue: "ANTHROPIC_API_KEY not found"
**Solution**: Add to `.env` file and restart backend

### Issue: Documents not categorizing
**Solution**: Check Claude API quota and limits

### Issue: Search not working
**Solution**: Ensure OpenAI API key is valid and has embeddings enabled

### Issue: Timeline empty
**Solution**: Documents need dates. Re-upload documents with dates or add dates manually

### Issue: Port 8000 already in use
**Solution**: Change port:
```bash
python -m uvicorn main:app --port 8001
```

## Next Steps

### 1. Customize Categories
Modify `DocumentCategory` enum in `ai_processor.py` to add custom categories for your use case.

### 2. Adjust Relationship Detection
Edit the relationship detection prompt in `ai_processor.py` to find different relationship types.

### 3. Deploy to Production
Follow `DEPLOYMENT.md` for:
- Docker containerization
- Cloud deployment (AWS, GCP, Azure)
- Database setup
- Scaling configuration

### 4. Add More Features
- Multi-user support
- Team collaboration
- OAuth integration
- Portfolio generation
- Career recommendations

## File Structure Reference

```
digital-identity-system/
├── README.md                  # Main documentation
├── QUICKSTART.md             # This file
├── THOUGHT_PROCESS.md        # Design decisions
├── API_REFERENCE.md          # API documentation
├── DEPLOYMENT.md             # Production setup
├── docker-compose.yml        # Service definitions
│
├── backend/
│   ├── main.py              # FastAPI app entry
│   ├── ai_processor.py       # Claude integration
│   ├── embedding_service.py  # OpenAI embeddings
│   ├── knowledge_graph.py    # Relationship engine
│   ├── app/
│   │   ├── models/          # Data models
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # Business logic
│   │   └── utils/           # Utilities
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/      # React components
│   │   ├── hooks/           # Custom hooks
│   │   ├── services/        # API client
│   │   └── styles/
│   ├── package.json
│   └── .env.example
│
└── docs/
    ├── ARCHITECTURE.md
    ├── API_REFERENCE.md
    ├── THOUGHT_PROCESS.md
    └── DATABASE_SCHEMA.md
```

## Key Concepts

### Categories
- **Certification**: Course completions, exams, credentials
- **Project**: Personal or professional projects
- **Internship**: Work experience and internships
- **Skill**: Technical or soft skill documentation
- **Achievement**: Awards, recognitions, accomplishments
- **Academic**: Coursework, assignments, lecture notes
- **Resume**: CV, resume, professional summary

### Relationships
- **teaches**: Certification → Skill
- **uses**: Skill → Project
- **demonstrates**: Project → Achievement
- **develops**: Internship → Skill
- **requires**: Job → Skill
- **related_to**: Any ↔ Any (generic relationship)

### Search Types
- **Semantic**: Meaning-based search using embeddings
- **Keyword**: Exact term matching
- **Hybrid**: Combination of semantic and keyword
- **Graph**: Relationship-based search

## Performance Tips

1. **First Upload is Slowest**
   - ~10-15 seconds (API calls, embedding generation)
   - Subsequent uploads are cached

2. **Search Optimization**
   - First search query is slower (embedding generation)
   - Use vector database in production for <100ms queries

3. **Timeline Generation**
   - Faster with indexed dates
   - Limit to last 5 years for better performance

## Resources

- **Documentation**: `./docs/`
- **API Reference**: See `API_REFERENCE.md`
- **Design Decisions**: See `THOUGHT_PROCESS.md`
- **Architecture**: See `ARCHITECTURE.md` in `./docs/`

## Support

- **Issues**: GitHub Issues
- **Discussions**: GitHub Discussions
- **Email**: support@digitalidentity.dev
- **Docs**: https://docs.digitalidentity.dev

## What's Next?

1. ✅ Run the system (you're here!)
2. 📄 Upload sample documents
3. 🔍 Try semantic search
4. 🌳 Explore knowledge graph
5. 📈 Review timeline
6. 🚀 Deploy to production
7. 🧠 Integrate with your workflow

---

**Ready to own your digital identity?** Start uploading! 🚀
