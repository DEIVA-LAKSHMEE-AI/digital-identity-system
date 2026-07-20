"""
AI Processing Service - Core intelligence layer
Uses Claude API for categorization, skill extraction, and relationship detection
"""

import asyncio
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

try:
    from anthropic import Anthropic
except ImportError:
    Anthropic = None

logger = logging.getLogger(__name__)


class DocumentCategory(str, Enum):
    """Predefined document categories"""
    CERTIFICATION = "Certification"
    PROJECT = "Project"
    INTERNSHIP = "Internship"
    SKILL = "Skill"
    ACHIEVEMENT = "Achievement"
    ACADEMIC = "Academic"
    RESUME = "Resume"
    OTHER = "Other"


class AIProcessor:
    """
    Intelligent document processing using Claude API
    
    Handles:
    - Automatic categorization
    - Skill extraction
    - Date extraction
    - Relationship detection
    - Timeline event generation
    """
    
    def __init__(self, api_key: str):
        """Initialize Claude API client"""
        if Anthropic is None:
            raise ImportError("anthropic library required. Install: pip install anthropic")
        
        self.client = Anthropic(api_key=api_key)
        self.model = "claude-opus-4-6"
        self.temperature = 0.2  # Low temp for categorization consistency
    
    async def categorize_document(self, content: str, filename: str = "") -> Dict[str, Any]:
        """
        Analyze document and determine its category
        
        Args:
            content: Extracted text from document
            filename: Original filename (provides additional context)
        
        Returns:
            {
                "category": "Certification|Project|Internship|etc",
                "confidence": 0.0-1.0,
                "reasoning": "Why this category",
                "keywords": ["python", "ml", "coursera"]
            }
        """
        
        prompt = f"""You are a document categorization expert. Analyze this document and determine its category.

Document filename: {filename}
Content (first 2000 chars): {content[:2000]}

Categorize this document into ONE of these categories:
1. CERTIFICATION - Course completion, exam pass, professional credential (Coursera, Udacity, Google, etc)
2. PROJECT - Coding project, research, portfolio piece, hackathon
3. INTERNSHIP - Work experience, internship report, job experience
4. SKILL - Technical skill, soft skill, capability documentation
5. ACHIEVEMENT - Award, recognition, accomplishment, publication
6. ACADEMIC - Course material, assignment, lecture notes, reading
7. RESUME - CV, resume, professional summary
8. OTHER - Doesn't fit above categories

Respond with ONLY valid JSON:
{{
    "category": "Certification|Project|Internship|Skill|Achievement|Academic|Resume|Other",
    "confidence": 0.85,
    "reasoning": "This appears to be a certification from Coursera because...",
    "keywords": ["python", "machine learning", "programming"]
}}
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            # Extract JSON from response
            response_text = response.content[0].text
            result = json.loads(response_text)
            
            # Validate response
            if "category" not in result or result["category"] not in [c.value for c in DocumentCategory]:
                result["category"] = DocumentCategory.OTHER.value
            
            result["confidence"] = float(result.get("confidence", 0.5))
            result["keywords"] = result.get("keywords", [])
            
            return result
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response: {response_text}")
            return {
                "category": DocumentCategory.OTHER.value,
                "confidence": 0.0,
                "reasoning": "JSON parsing failed",
                "keywords": []
            }
        except Exception as e:
            logger.error(f"Categorization error: {e}")
            raise
    
    async def extract_skills(self, content: str) -> Dict[str, Any]:
        """
        Extract skills mentioned in document
        
        Returns:
            {
                "technical_skills": ["Python", "Machine Learning", "SQL"],
                "soft_skills": ["Leadership", "Communication"],
                "frameworks": ["React", "TensorFlow"],
                "certifications": ["AWS Solutions Architect"],
                "proficiency_levels": {
                    "Python": "Expert",
                    "ML": "Intermediate"
                }
            }
        """
        
        prompt = f"""Extract all skills from this document. Include technical skills, soft skills, frameworks, and certifications.

Content: {content[:2000]}

Respond with ONLY valid JSON:
{{
    "technical_skills": ["Python", "SQL", "Machine Learning", "Data Analysis"],
    "soft_skills": ["Leadership", "Communication", "Problem Solving"],
    "frameworks": ["TensorFlow", "React", "Django"],
    "certifications": ["AWS Solutions Architect Associate"],
    "proficiency_levels": {{
        "Python": "Expert",
        "SQL": "Advanced",
        "Machine Learning": "Intermediate"
    }}
}}
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=800,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result = json.loads(response.content[0].text)
            
            # Validate and clean
            result["technical_skills"] = result.get("technical_skills", [])
            result["soft_skills"] = result.get("soft_skills", [])
            result["frameworks"] = result.get("frameworks", [])
            result["certifications"] = result.get("certifications", [])
            result["proficiency_levels"] = result.get("proficiency_levels", {})
            
            return result
            
        except Exception as e:
            logger.error(f"Skill extraction error: {e}")
            return {
                "technical_skills": [],
                "soft_skills": [],
                "frameworks": [],
                "certifications": [],
                "proficiency_levels": {}
            }
    
    async def extract_date_info(self, content: str) -> Dict[str, Any]:
        """
        Extract dates, time periods, and temporal information
        
        Returns:
            {
                "start_date": "2023-03-15",
                "end_date": "2023-06-15",
                "duration_months": 3,
                "key_dates": [
                    {"date": "2023-05-20", "event": "Completed capstone project"}
                ]
            }
        """
        
        prompt = f"""Extract temporal information from this document.

Content: {content[:2000]}

Find:
1. Start date (YYYY-MM-DD format)
2. End date (YYYY-MM-DD format)
3. Duration in months
4. Key milestone dates

Respond with ONLY valid JSON:
{{
    "start_date": "2023-03-15",
    "end_date": "2023-06-15",
    "duration_months": 3,
    "key_dates": [
        {{"date": "2023-05-20", "event": "Completed capstone project"}},
        {{"date": "2023-04-01", "event": "Started coursework"}}
    ]
}}
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=500,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result = json.loads(response.content[0].text)
            return result
            
        except Exception as e:
            logger.error(f"Date extraction error: {e}")
            return {
                "start_date": None,
                "end_date": None,
                "duration_months": 0,
                "key_dates": []
            }
    
    async def detect_relationships(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect relationships between multiple documents
        
        Args:
            documents: List of document objects with content
            
        Returns:
            List of relationships:
            [
                {
                    "source": "Python Certification",
                    "target": "ML Project",
                    "relationship": "Certification teaches skill used in project",
                    "type": "Skill->Project",
                    "strength": 0.85
                }
            ]
        """
        
        # Prepare document summaries for relationship detection
        doc_summaries = []
        for doc in documents:
            summary = f"- {doc.get('filename', 'Unknown')} ({doc.get('category', 'Unknown')}): {doc.get('content', '')[:500]}"
            doc_summaries.append(summary)
        
        doc_list = "\n".join(doc_summaries)
        
        prompt = f"""Analyze these documents and identify meaningful connections between them.

Documents:
{doc_list}

Find relationships like:
- Certification → Skill (what skill does this certificate teach?)
- Skill → Project (which projects use this skill?)
- Project → Internship (internship relates to this project?)
- Internship → Achievement (career progression)

For each relationship, estimate connection strength (0.0-1.0).

Respond with ONLY valid JSON array:
[
    {{
        "source": "Python Certification",
        "target": "ML Project",
        "relationship": "Certification teaches Python, used in ML Project",
        "type": "Skill->Project",
        "strength": 0.85
    }},
    {{
        "source": "ML Internship",
        "target": "ML Project",
        "relationship": "Skills learned in internship applied in project",
        "type": "Experience->Project",
        "strength": 0.72
    }}
]
"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                temperature=0.3,  # Slightly higher for creative relationship finding
                messages=[{"role": "user", "content": prompt}]
            )
            
            # Extract JSON array
            response_text = response.content[0].text
            
            # Handle potential markdown code blocks
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0]
            
            relationships = json.loads(response_text.strip())
            
            # Validate relationships
            valid_relationships = []
            for rel in relationships:
                if all(k in rel for k in ["source", "target", "relationship", "type", "strength"]):
                    rel["strength"] = min(1.0, max(0.0, float(rel.get("strength", 0.5))))
                    valid_relationships.append(rel)
            
            return valid_relationships
            
        except Exception as e:
            logger.error(f"Relationship detection error: {e}")
            return []
    
    async def generate_summary(self, content: str, category: str) -> str:
        """
        Generate a brief summary of document
        
        Args:
            content: Document content
            category: Document category
            
        Returns:
            Brief summary (1-2 sentences)
        """
        
        prompt = f"""Summarize this {category} document in 1-2 sentences.

Content: {content[:1500]}

Summary:"""
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=200,
                temperature=self.temperature,
                messages=[{"role": "user", "content": prompt}]
            )
            
            return response.content[0].text.strip()
            
        except Exception as e:
            logger.error(f"Summary generation error: {e}")
            return "Unable to generate summary"
    
    async def process_document_comprehensive(self, content: str, filename: str) -> Dict[str, Any]:
        """
        Complete document processing pipeline
        
        Returns complete analysis in one call:
        {
            "category": "Certification",
            "category_confidence": 0.95,
            "skills": {...},
            "dates": {...},
            "summary": "..."
        }
        """
        
        try:
            # Run all tasks in parallel
            categorization, skills, dates, summary = await asyncio.gather(
                self.categorize_document(content, filename),
                self.extract_skills(content),
                self.extract_date_info(content),
                self.generate_summary(content, "document")
            )
            
            return {
                "category": categorization.get("category"),
                "category_confidence": categorization.get("confidence", 0.0),
                "category_reasoning": categorization.get("reasoning", ""),
                "keywords": categorization.get("keywords", []),
                "technical_skills": skills.get("technical_skills", []),
                "soft_skills": skills.get("soft_skills", []),
                "frameworks": skills.get("frameworks", []),
                "certifications": skills.get("certifications", []),
                "proficiency_levels": skills.get("proficiency_levels", {}),
                "start_date": dates.get("start_date"),
                "end_date": dates.get("end_date"),
                "duration_months": dates.get("duration_months", 0),
                "key_dates": dates.get("key_dates", []),
                "summary": summary,
                "processed_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Comprehensive processing error: {e}")
            raise


# Example usage
if __name__ == "__main__":
    import os
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    processor = AIProcessor(api_key)
    
    # Example document
    sample_content = """
    Python for Data Science Certification
    Completed: March 15, 2023
    
    This course covered:
    - Python fundamentals and data structures
    - Pandas and NumPy for data analysis
    - Data visualization with Matplotlib and Seaborn
    - Introduction to Machine Learning
    - Real-world projects with real datasets
    
    Final Project: Built a housing price prediction model using linear regression
    and achieved 85% accuracy on test set.
    
    Skills Acquired:
    - Python programming
    - Data analysis
    - Machine learning basics
    - Data visualization
    """
    
    # Run async function
    async def test():
        result = await processor.process_document_comprehensive(
            sample_content,
            "Python_DataScience_Cert.pdf"
        )
        print(json.dumps(result, indent=2))
    
    asyncio.run(test())
