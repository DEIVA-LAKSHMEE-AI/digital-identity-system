# Digital Identity System - API Reference

## Base URL

```
http://localhost:8000/api
```

## Authentication

All endpoints require API key in header:

```
Authorization: Bearer YOUR_API_KEY
```

## Core Endpoints

### Documents

#### Upload Document
```
POST /documents/upload
Content-Type: multipart/form-data

Body:
- file: Binary file (PDF, DOCX, PNG, etc)
- user_id: string (user identifier)
- tags: string[] (optional: manual tags)

Response (200):
{
  "id": "doc_abc123",
  "filename": "Python_Cert.pdf",
  "category": "Certification",
  "category_confidence": 0.95,
  "skills": ["Python", "Data Analysis"],
  "dates": {
    "start_date": "2023-03-15",
    "end_date": "2023-06-15"
  },
  "summary": "Python programming certification from Coursera",
  "embedding": [0.1, 0.2, ...],
  "upload_date": "2024-01-15T10:30:00Z"
}
```

#### List Documents
```
GET /documents?user_id=USER_ID&category=Certification&limit=20&offset=0

Response (200):
{
  "documents": [
    {
      "id": "doc_1",
      "filename": "Python_Cert.pdf",
      "category": "Certification",
      "upload_date": "2024-01-15T10:30:00Z",
      "relevance_score": 0.95
    }
  ],
  "total": 42,
  "limit": 20,
  "offset": 0
}
```

#### Get Document Details
```
GET /documents/{document_id}

Response (200):
{
  "id": "doc_abc123",
  "filename": "Python_Cert.pdf",
  "category": "Certification",
  "content": "Full extracted text...",
  "metadata": {
    "pages": 15,
    "organization": "Coursera",
    "instructor": "John Doe"
  },
  "skills": ["Python", "Data Analysis"],
  "relationships": [
    {
      "target_id": "doc_xyz789",
      "target_name": "ML Project",
      "relationship": "Skill used in project",
      "strength": 0.85
    }
  ],
  "created_at": "2024-01-15T10:30:00Z"
}
```

#### Delete Document
```
DELETE /documents/{document_id}

Response (204): No content
```

#### Update Document
```
PATCH /documents/{document_id}

Body (any combination):
{
  "category": "Project",
  "tags": ["python", "ml", "new-tag"],
  "metadata": {
    "organization": "Updated Company"
  }
}

Response (200): Updated document object
```

### Search

#### Semantic Search
```
POST /search

Body:
{
  "query": "Show me all my AI projects",
  "limit": 10,
  "filters": {
    "category": "Project",
    "start_date": "2023-01-01",
    "end_date": "2024-12-31"
  }
}

Response (200):
{
  "results": [
    {
      "id": "doc_1",
      "filename": "AI_Portfolio.md",
      "category": "Project",
      "relevance_score": 0.94,
      "match_reason": "Semantic match for AI and machine learning"
    }
  ],
  "total": 3,
  "query_embedding": [0.1, 0.2, ...],
  "search_time_ms": 45
}
```

#### Tag-Based Search
```
GET /search/tags?tags=python,ml&operator=AND&limit=20

Response (200):
{
  "results": [
    {
      "id": "doc_1",
      "filename": "Python_Cert.pdf",
      "category": "Certification",
      "tags": ["python", "ml"]
    }
  ],
  "total": 5
}
```

#### Get Search Suggestions
```
GET /search/suggestions?query=python&limit=5

Response (200):
{
  "suggestions": [
    {
      "type": "tag",
      "value": "python",
      "count": 8
    },
    {
      "type": "category",
      "value": "Project",
      "count": 3
    },
    {
      "type": "skill",
      "value": "Python Programming",
      "count": 5
    }
  ]
}
```

#### Advanced Search
```
POST /search/advanced

Body:
{
  "queries": [
    {
      "field": "category",
      "operator": "equals",
      "value": "Certification"
    },
    {
      "field": "skills",
      "operator": "contains",
      "value": "python"
    }
  ],
  "combine": "AND"
}

Response (200): Filtered results
```

### Knowledge Graph

#### Get All Nodes
```
GET /graph/nodes?type=Skill&user_id=USER_ID

Response (200):
{
  "nodes": [
    {
      "id": "skill_python",
      "type": "Skill",
      "label": "Python",
      "importance": 0.87,
      "connections": 12
    }
  ],
  "total": 45
}
```

#### Get All Relationships
```
GET /graph/relationships?type=teaches&strength_min=0.7

Response (200):
{
  "relationships": [
    {
      "source_id": "doc_cert_1",
      "source_label": "Python Certification",
      "target_id": "skill_python",
      "target_label": "Python",
      "type": "teaches",
      "strength": 0.95,
      "evidence": "Certificate covers Python programming"
    }
  ],
  "total": 32
}
```

#### Get Connected Nodes
```
GET /graph/{node_id}/connected?depth=2

Response (200):
{
  "center": {
    "id": "skill_python",
    "label": "Python",
    "type": "Skill"
  },
  "neighbors": [
    {
      "id": "doc_cert_1",
      "label": "Python Certification",
      "relationship": "taught_by",
      "strength": 0.95
    }
  ],
  "distance_2": [
    {
      "id": "project_ml",
      "label": "ML Project",
      "path": "Python <- Certificate -> Projects"
    }
  ]
}
```

#### Find Path Between Nodes
```
GET /graph/path/{source_id}/{target_id}

Response (200):
{
  "path": [
    {
      "id": "doc_cert_1",
      "label": "Python Certification",
      "type": "Document"
    },
    {
      "id": "skill_python",
      "label": "Python",
      "type": "Skill",
      "relationship": "teaches"
    },
    {
      "id": "project_ml",
      "label": "ML Project",
      "type": "Document",
      "relationship": "uses"
    }
  ],
  "distance": 3,
  "strength": 0.88
}
```

#### Get Graph Statistics
```
GET /graph/stats

Response (200):
{
  "total_nodes": 145,
  "total_edges": 287,
  "node_types": {
    "Document": 42,
    "Skill": 56,
    "Organization": 12,
    "Date": 35
  },
  "relationship_types": {
    "teaches": 24,
    "uses": 31,
    "demonstrates": 18,
    "develops": 15
  },
  "density": 0.34,
  "connected_components": 3,
  "average_path_length": 2.4
}
```

### Timeline

#### Get Full Timeline
```
GET /timeline?user_id=USER_ID

Response (200):
{
  "events": [
    {
      "date": "2023-03-15",
      "title": "Python Certification",
      "category": "Certification",
      "document_id": "doc_1",
      "description": "Completed Python for Data Science",
      "color": "#3B8BD4"
    },
    {
      "date": "2024-06-30",
      "title": "ML Internship",
      "category": "Internship",
      "document_id": "doc_2",
      "description": "Internship at Tech Company",
      "color": "#D85A30"
    }
  ],
  "total": 18,
  "span": {
    "start": "2023-01-01",
    "end": "2024-12-31"
  }
}
```

#### Get Timeline by Year
```
GET /timeline/2024?user_id=USER_ID

Response (200):
{
  "year": 2024,
  "events": [
    {
      "date": "2024-01-15",
      "title": "Event",
      "category": "Achievement"
    }
  ],
  "months_with_events": [1, 3, 6, 8]
}
```

#### Get Timeline by Category
```
GET /timeline/categories?user_id=USER_ID

Response (200):
{
  "categories": {
    "Certification": [
      {
        "date": "2023-03-15",
        "title": "Python Cert",
        "count": 3
      }
    ],
    "Project": [
      {
        "date": "2024-08-20",
        "title": "AI Project",
        "count": 1
      }
    ]
  }
}
```

#### Generate Career Timeline Narrative
```
GET /timeline/narrative

Response (200):
{
  "narrative": "Your professional journey began in 2023 with a Python certification from Coursera. This led to developing data analysis skills, which you applied in your 2024 internship at Tech Company. During your internship, you worked on machine learning projects and later contributed to the team's portfolio...",
  "milestones": [
    {
      "date": "2023-03-15",
      "milestone": "Foundation: Python Certification",
      "impact": "Established programming fundamentals"
    }
  ],
  "trajectory": "Progressive skill development with practical application"
}
```

### Analysis

#### Get Skill Analysis
```
GET /analysis/skills

Response (200):
{
  "total_skills": 45,
  "technical_skills": {
    "Python": {
      "frequency": 8,
      "documents": 8,
      "proficiency": "Expert",
      "learned_from": ["cert_1", "internship_2"],
      "applied_in": ["project_1", "project_3"]
    }
  },
  "skill_clusters": {
    "Data Science": ["Python", "SQL", "ML", "Data Analysis"],
    "Web Development": ["React", "Node.js", "CSS"],
    "Leadership": ["Project Management", "Communication"]
  },
  "skill_gaps": [
    {
      "skill": "Docker",
      "required_by": ["Internship Best Practices"],
      "gap_score": 0.7
    }
  ]
}
```

#### Get Diversity Score
```
GET /analysis/diversity

Response (200):
{
  "document_diversity": 0.78,
  "skill_diversity": 0.82,
  "category_distribution": {
    "Certification": 0.15,
    "Project": 0.35,
    "Internship": 0.10,
    "Achievement": 0.20,
    "Academic": 0.20
  },
  "recommendation": "Good breadth of experiences with strong focus on projects"
}
```

#### Get Career Insights
```
GET /analysis/career

Response (200):
{
  "career_stage": "Early Career",
  "primary_focus": "Data Science & Machine Learning",
  "growth_trajectory": "Upward",
  "strengths": [
    {
      "skill": "Python",
      "evidence": 8,
      "applications": 3
    }
  ],
  "next_steps": [
    "Deepen machine learning knowledge",
    "Gain leadership experience",
    "Expand cloud platform expertise"
  ]
}
```

### Export & Sharing

#### Export Profile as JSON
```
GET /export/json?include=documents,timeline,graph,skills

Response (200):
Binary JSON file with complete profile
```

#### Export as Resume
```
POST /export/resume

Body:
{
  "template": "modern|classic|minimal",
  "sections": ["summary", "experience", "skills", "education"],
  "format": "pdf|docx"
}

Response (200):
Binary PDF/DOCX file
```

#### Export as Portfolio
```
POST /export/portfolio

Body:
{
  "projects_limit": 5,
  "skills_min_frequency": 3,
  "format": "html|markdown"
}

Response (200):
HTML/Markdown portfolio
```

#### Create Shareable Link
```
POST /share

Body:
{
  "expires_in": 7,  # days
  "access_level": "view|interact",
  "include": ["timeline", "graph", "skills"]
}

Response (201):
{
  "share_link": "https://identity.dev/share/abc123xyz",
  "share_code": "abc123xyz",
  "expires_at": "2024-01-22T10:30:00Z",
  "access_level": "view"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "error": "invalid_request",
  "message": "Missing required field: user_id",
  "status": 400
}
```

### 401 Unauthorized
```json
{
  "error": "unauthorized",
  "message": "Invalid or missing API key",
  "status": 401
}
```

### 404 Not Found
```json
{
  "error": "not_found",
  "message": "Document not found: doc_abc123",
  "status": 404
}
```

### 429 Too Many Requests
```json
{
  "error": "rate_limit_exceeded",
  "message": "Rate limit: 100 requests per minute",
  "retry_after": 45,
  "status": 429
}
```

### 500 Internal Server Error
```json
{
  "error": "internal_error",
  "message": "An unexpected error occurred",
  "request_id": "req_xyz123",
  "status": 500
}
```

## Rate Limits

- Free tier: 100 requests/minute
- Pro tier: 1,000 requests/minute
- Enterprise: Custom

Limits reset every minute.

## Pagination

All list endpoints support pagination:

```
GET /documents?limit=20&offset=40
```

Response includes:
```json
{
  "data": [...],
  "total": 150,
  "limit": 20,
  "offset": 40,
  "has_next": true,
  "has_previous": true
}
```

## Batch Operations

#### Process Multiple Uploads
```
POST /batch/upload

Body:
{
  "uploads": [
    {"file": Binary1, "tags": ["python"]},
    {"file": Binary2, "tags": ["ml"]}
  ]
}

Response:
{
  "results": [
    {"id": "doc_1", "status": "success"},
    {"id": "doc_2", "status": "success"}
  ],
  "processed": 2,
  "failed": 0
}
```

## Webhooks

Register webhook for document events:

```
POST /webhooks

Body:
{
  "url": "https://yourapp.com/webhook",
  "events": ["document.uploaded", "relationship.detected"],
  "secret": "webhook_secret_xyz"
}

Webhook events delivered as POST:
{
  "event": "document.uploaded",
  "data": {
    "document_id": "doc_1",
    "category": "Certification"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Code Examples

### Python
```python
import requests

BASE_URL = "http://localhost:8000/api"
headers = {"Authorization": "Bearer YOUR_API_KEY"}

# Search
response = requests.post(
    f"{BASE_URL}/search",
    json={"query": "Python projects"},
    headers=headers
)
results = response.json()["results"]
```

### JavaScript
```javascript
const BASE_URL = "http://localhost:8000/api";
const apiKey = "YOUR_API_KEY";

// Semantic search
const response = await fetch(`${BASE_URL}/search`, {
  method: "POST",
  headers: {
    "Authorization": `Bearer ${apiKey}`,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    query: "Show my AI projects",
    limit: 10
  })
});

const data = await response.json();
```

### cURL
```bash
curl -X POST "http://localhost:8000/api/search" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Python projects",
    "limit": 10
  }'
```

---

**API Version**: 1.0.0  
**Last Updated**: 2024-01-15  
**Documentation**: https://docs.digitalidentity.dev
