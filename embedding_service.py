"""
Embedding & Semantic Search Service
Handles vector generation and similarity search for intelligent document retrieval
"""

import json
import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

try:
    import openai
    from openai import OpenAI
except ImportError:
    OpenAI = None

logger = logging.getLogger(__name__)


@dataclass
class Document:
    """Document representation with embedding"""
    id: str
    filename: str
    category: str
    content: str
    embedding: List[float]
    metadata: Dict[str, Any]
    created_at: str
    relevance_score: float = 0.0


class EmbeddingService:
    """
    Handles text-to-vector conversion and semantic search
    
    Uses OpenAI embeddings API:
    - Model: text-embedding-3-small (1536 dimensions)
    - Optimized for semantic similarity
    - Fast and cost-effective
    """
    
    def __init__(self, api_key: str, model: str = "text-embedding-3-small"):
        """
        Initialize embedding service
        
        Args:
            api_key: OpenAI API key
            model: Embedding model to use
        """
        if OpenAI is None:
            raise ImportError("openai library required. Install: pip install openai")
        
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.embedding_dimension = 1536 if "small" in model else 3072
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding vector for text
        
        Args:
            text: Text to embed
            
        Returns:
            List of floats (embedding vector)
        """
        try:
            # Truncate long texts
            text = text[:8191]  # Max tokens for embedding model
            
            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )
            
            embedding = response.data[0].embedding
            
            # Normalize embedding
            embedding = np.array(embedding)
            embedding = embedding / np.linalg.norm(embedding)
            
            return embedding.tolist()
            
        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            raise
    
    async def generate_batch_embeddings(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate embeddings for multiple documents efficiently
        
        Args:
            documents: List of document dicts with 'content' field
            
        Returns:
            Same documents with 'embedding' field added
        """
        
        # Prepare texts for embedding
        texts = [doc.get("content", "")[:8191] for doc in documents]
        
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            
            # Add embeddings to documents
            for i, doc in enumerate(documents):
                embedding = response.data[i].embedding
                # Normalize
                embedding = np.array(embedding)
                embedding = embedding / np.linalg.norm(embedding)
                doc["embedding"] = embedding.tolist()
            
            return documents
            
        except Exception as e:
            logger.error(f"Batch embedding failed: {e}")
            raise
    
    def semantic_search(
        self,
        query: str,
        documents: List[Document],
        top_k: int = 10,
        threshold: float = 0.3
    ) -> List[Document]:
        """
        Search documents by semantic similarity
        
        Uses cosine similarity: similarity = dot_product(query_emb, doc_emb)
        (works because embeddings are normalized)
        
        Args:
            query: Search query text
            documents: List of indexed documents
            top_k: Return top k results
            threshold: Minimum similarity score (0-1)
            
        Returns:
            List of relevant documents sorted by relevance
        """
        
        try:
            # Generate query embedding
            query_embedding = np.array(self.generate_embedding(query))
            
            # Calculate similarities
            similarities = []
            for doc in documents:
                if not doc.embedding:
                    continue
                
                doc_embedding = np.array(doc.embedding)
                
                # Cosine similarity (dot product of normalized vectors)
                similarity = np.dot(query_embedding, doc_embedding)
                similarity = float(similarity)
                
                if similarity >= threshold:
                    doc.relevance_score = similarity
                    similarities.append((doc, similarity))
            
            # Sort by similarity
            similarities.sort(key=lambda x: x[1], reverse=True)
            
            # Return top-k
            return [doc for doc, _ in similarities[:top_k]]
            
        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []
    
    def hybrid_search(
        self,
        query: str,
        documents: List[Document],
        top_k: int = 10,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3
    ) -> List[Document]:
        """
        Hybrid search combining semantic and keyword matching
        
        Useful for:
        - Very specific queries (e.g., "Python certification")
        - Balancing relevance with exact matches
        
        Args:
            query: Search query
            documents: Documents to search
            top_k: Return top k results
            semantic_weight: Weight for semantic matching (0-1)
            keyword_weight: Weight for keyword matching (0-1)
            
        Returns:
            Ranked list of documents
        """
        
        # Semantic search scores
        semantic_results = self.semantic_search(query, documents, top_k=len(documents), threshold=0.0)
        semantic_scores = {doc.id: doc.relevance_score for doc in semantic_results}
        
        # Keyword search scores
        query_terms = set(query.lower().split())
        keyword_scores = {}
        
        for doc in documents:
            content_lower = (doc.content + " " + doc.filename).lower()
            matches = sum(1 for term in query_terms if term in content_lower)
            keyword_scores[doc.id] = matches / len(query_terms) if query_terms else 0
        
        # Combine scores
        combined_scores = {}
        for doc in documents:
            semantic = semantic_scores.get(doc.id, 0)
            keyword = keyword_scores.get(doc.id, 0)
            combined = (semantic * semantic_weight) + (keyword * keyword_weight)
            combined_scores[doc.id] = combined
        
        # Sort and return
        sorted_docs = sorted(
            documents,
            key=lambda doc: combined_scores.get(doc.id, 0),
            reverse=True
        )
        
        return sorted_docs[:top_k]
    
    def find_similar_documents(
        self,
        document: Document,
        documents: List[Document],
        top_k: int = 5
    ) -> List[Document]:
        """
        Find documents similar to given document
        
        Useful for:
        - "Show more like this"
        - Identifying related documents
        - Finding duplicate/near-duplicate documents
        """
        
        if not document.embedding:
            return []
        
        query_embedding = np.array(document.embedding)
        
        similarities = []
        for doc in documents:
            if doc.id == document.id or not doc.embedding:
                continue
            
            doc_embedding = np.array(doc.embedding)
            similarity = np.dot(query_embedding, doc_embedding)
            
            if similarity > 0:  # Only positive similarities
                doc.relevance_score = float(similarity)
                similarities.append((doc, similarity))
        
        similarities.sort(key=lambda x: x[1], reverse=True)
        return [doc for doc, _ in similarities[:top_k]]
    
    def cluster_documents(
        self,
        documents: List[Document],
        num_clusters: int = 5,
        algorithm: str = "kmeans"
    ) -> Dict[int, List[Document]]:
        """
        Cluster documents by semantic similarity
        
        Useful for:
        - Grouping related documents
        - Finding document themes
        - Portfolio organization
        
        Args:
            documents: Documents to cluster
            num_clusters: Number of clusters
            algorithm: Clustering algorithm (kmeans, hierarchical)
            
        Returns:
            Dict mapping cluster_id to list of documents
        """
        
        try:
            from sklearn.cluster import KMeans
            
            # Extract embeddings
            embeddings = np.array([doc.embedding for doc in documents if doc.embedding])
            
            if len(embeddings) < num_clusters:
                num_clusters = len(embeddings)
            
            # Cluster
            kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init=10)
            labels = kmeans.fit_predict(embeddings)
            
            # Group documents
            clusters = {}
            for i, doc in enumerate(documents):
                if doc.embedding:
                    cluster_id = int(labels[i])
                    if cluster_id not in clusters:
                        clusters[cluster_id] = []
                    clusters[cluster_id].append(doc)
            
            return clusters
            
        except ImportError:
            logger.error("scikit-learn required for clustering. Install: pip install scikit-learn")
            return {}
        except Exception as e:
            logger.error(f"Clustering failed: {e}")
            return {}
    
    def calculate_diversity_score(
        self,
        documents: List[Document]
    ) -> float:
        """
        Calculate semantic diversity of document collection
        
        Returns:
        - 0.0: All documents are identical
        - 1.0: Documents are maximally different
        
        Useful for:
        - Assessing portfolio breadth
        - Quality control
        """
        
        if len(documents) < 2:
            return 0.0
        
        try:
            embeddings = np.array([doc.embedding for doc in documents if doc.embedding])
            
            if len(embeddings) < 2:
                return 0.0
            
            # Pairwise distances
            distances = []
            for i in range(len(embeddings)):
                for j in range(i + 1, len(embeddings)):
                    # Cosine distance = 1 - cosine_similarity
                    dist = 1 - np.dot(embeddings[i], embeddings[j])
                    distances.append(dist)
            
            # Average distance normalized
            avg_distance = np.mean(distances)
            diversity = min(1.0, avg_distance)
            
            return float(diversity)
            
        except Exception as e:
            logger.error(f"Diversity calculation failed: {e}")
            return 0.0


class VectorDatabase:
    """
    In-memory vector database implementation
    
    In production, use:
    - Pinecone: Managed vector DB
    - Weaviate: Open-source vector DB
    - Milvus: Scalable vector DB
    """
    
    def __init__(self):
        """Initialize in-memory database"""
        self.documents: Dict[str, Document] = {}
    
    def add_document(self, document: Document) -> None:
        """Add document to database"""
        self.documents[document.id] = document
    
    def add_documents(self, documents: List[Document]) -> None:
        """Add multiple documents"""
        for doc in documents:
            self.add_document(doc)
    
    def remove_document(self, doc_id: str) -> None:
        """Remove document from database"""
        if doc_id in self.documents:
            del self.documents[doc_id]
    
    def get_all_documents(self) -> List[Document]:
        """Get all documents"""
        return list(self.documents.values())
    
    def search(
        self,
        query: str,
        embedding_service: EmbeddingService,
        top_k: int = 10,
        **kwargs
    ) -> List[Document]:
        """Search documents using embedding service"""
        documents = self.get_all_documents()
        return embedding_service.semantic_search(query, documents, top_k, **kwargs)
    
    def export_to_json(self) -> str:
        """Export database to JSON"""
        docs_dict = []
        for doc in self.documents.values():
            doc_data = asdict(doc)
            docs_dict.append(doc_data)
        return json.dumps(docs_dict, indent=2)


# Example usage
if __name__ == "__main__":
    import os
    from datetime import datetime
    
    # Initialize
    api_key = os.getenv("OPENAI_API_KEY")
    embedding_service = EmbeddingService(api_key)
    vector_db = VectorDatabase()
    
    # Create sample documents
    doc1 = Document(
        id="1",
        filename="Python_Certification.pdf",
        category="Certification",
        content="Python for Data Science - Learn pandas, NumPy, scikit-learn",
        embedding=embedding_service.generate_embedding("Python data science certification"),
        metadata={"source": "Coursera", "year": 2023},
        created_at=datetime.now().isoformat()
    )
    
    doc2 = Document(
        id="2",
        filename="ML_Project.md",
        category="Project",
        content="Built a machine learning model using Python and scikit-learn",
        embedding=embedding_service.generate_embedding("Python machine learning project"),
        metadata={"topic": "Machine Learning"},
        created_at=datetime.now().isoformat()
    )
    
    # Add to database
    vector_db.add_documents([doc1, doc2])
    
    # Search
    results = vector_db.search("Python projects", embedding_service, top_k=5)
    print(f"Found {len(results)} results:")
    for doc in results:
        print(f"- {doc.filename}: {doc.relevance_score:.2%} relevance")
