import chromadb
from chromadb.config import Settings
import os
from typing import Optional, Dict, List

class ChromaDBClient:
    def __init__(self, persist_directory=None):
        """Initialize ChromaDB client with persistent storage"""
        # Use absolute path to ensure consistency across different working directories
        if persist_directory is None:
            # Get the talent-casting root directory
            current_dir = os.path.dirname(os.path.abspath(__file__))  # database/
            talent_casting_root = os.path.dirname(current_dir)  # talent-casting/
            persist_directory = os.path.join(talent_casting_root, "data", "chroma_db")
        
        self.persist_directory = persist_directory
        os.makedirs(persist_directory, exist_ok=True)
        
        print(f"📁 ChromaDB using: {persist_directory}")
        
        self.client = chromadb.PersistentClient(path=persist_directory)
        
        # Multi-vector collections
        self.skills_collection = None
        self.demographics_collection = None
        self.physical_collection = None
        self.experience_collection = None
        
        # Legacy single-vector collection (for backward compatibility)
        self.talent_collection = None
    
    def get_or_create_skills_collection(self):
        """Get or create the skills embeddings collection"""
        if self.skills_collection is None:
            self.skills_collection = self.client.get_or_create_collection(
                name="talent_skills",
                metadata={"description": "Skills embeddings for talent profiles"}
            )
        return self.skills_collection
    
    def get_or_create_demographics_collection(self):
        """Get or create the demographics embeddings collection"""
        if self.demographics_collection is None:
            self.demographics_collection = self.client.get_or_create_collection(
                name="talent_demographics",
                metadata={"description": "Demographics embeddings for talent profiles"}
            )
        return self.demographics_collection
    
    def get_or_create_physical_collection(self):
        """Get or create the physical attributes embeddings collection"""
        if self.physical_collection is None:
            self.physical_collection = self.client.get_or_create_collection(
                name="talent_physical",
                metadata={"description": "Physical attributes embeddings for talent profiles"}
            )
        return self.physical_collection
    
    def get_or_create_experience_collection(self):
        """Get or create the experience embeddings collection"""
        if self.experience_collection is None:
            self.experience_collection = self.client.get_or_create_collection(
                name="talent_experience",
                metadata={"description": "Experience embeddings for talent profiles"}
            )
        return self.experience_collection
        
    def get_or_create_talent_collection(self):
        """Get or create the talent profiles collection (legacy)"""
        if self.talent_collection is None:
            self.talent_collection = self.client.get_or_create_collection(
                name="talent_profiles",
                metadata={"description": "Talent profile embeddings for semantic search"}
            )
        return self.talent_collection
    
    def add_talent_profile_multivector(self, talent_id: str, embeddings: Dict[str, List[float]], metadata: Dict):
        """
        Add talent profile with multi-vector embeddings
        
        Args:
            talent_id: Unique talent identifier
            embeddings: Dict with keys: 'skills', 'demographics', 'physical', 'experience'
            metadata: Profile metadata including structured fields for filtering
        """
        # Add to each specialized collection
        skills_coll = self.get_or_create_skills_collection()
        demo_coll = self.get_or_create_demographics_collection()
        physical_coll = self.get_or_create_physical_collection()
        exp_coll = self.get_or_create_experience_collection()
        
        skills_coll.add(
            ids=[talent_id],
            embeddings=[embeddings['skills']],
            metadatas=[metadata]
        )
        demo_coll.add(
            ids=[talent_id],
            embeddings=[embeddings['demographics']],
            metadatas=[metadata]
        )
        physical_coll.add(
            ids=[talent_id],
            embeddings=[embeddings['physical']],
            metadatas=[metadata]
        )
        exp_coll.add(
            ids=[talent_id],
            embeddings=[embeddings['experience']],
            metadatas=[metadata]
        )
    
    def add_talent_profiles_multivector_batch(self, talent_ids: List[str], 
                                               embeddings_list: List[Dict[str, List[float]]], 
                                               metadatas: List[Dict]):
        """
        Add multiple talent profiles with multi-vector embeddings in batch
        
        Args:
            talent_ids: List of talent IDs
            embeddings_list: List of embedding dicts (each with skills, demographics, physical, experience)
            metadatas: List of metadata dicts
        """
        skills_coll = self.get_or_create_skills_collection()
        demo_coll = self.get_or_create_demographics_collection()
        physical_coll = self.get_or_create_physical_collection()
        exp_coll = self.get_or_create_experience_collection()
        
        # Extract embeddings by category
        skills_embeddings = [emb['skills'] for emb in embeddings_list]
        demo_embeddings = [emb['demographics'] for emb in embeddings_list]
        physical_embeddings = [emb['physical'] for emb in embeddings_list]
        exp_embeddings = [emb['experience'] for emb in embeddings_list]
        
        # Batch add to each collection
        skills_coll.add(ids=talent_ids, embeddings=skills_embeddings, metadatas=metadatas)
        demo_coll.add(ids=talent_ids, embeddings=demo_embeddings, metadatas=metadatas)
        physical_coll.add(ids=talent_ids, embeddings=physical_embeddings, metadatas=metadatas)
        exp_coll.add(ids=talent_ids, embeddings=exp_embeddings, metadatas=metadatas)
    
    def search_talent_multivector(self, 
                                   role_embeddings: Dict[str, List[float]], 
                                   n_results: int = 50,
                                   age_range: Optional[tuple] = None,
                                   gender: Optional[str] = None,
                                   weights: Optional[Dict[str, float]] = None) -> List[Dict]:
        """
        Search using multi-vector embeddings with hard filters and weighted combination
        
        Args:
            role_embeddings: Dict with keys: 'skills', 'demographics', 'physical', 'experience'
            n_results: Number of candidates to retrieve from each collection
            age_range: Tuple of (min_age, max_age) for hard filtering
            gender: Required gender (exact match, case-insensitive)
            weights: Feature weights (default: skills=0.4, demographics=0.2, physical=0.2, experience=0.2)
        
        Returns:
            List of candidates with combined scores
        """
        if weights is None:
            weights = {
                'skills': 0.40,
                'demographics': 0.20,
                'physical': 0.20,
                'experience': 0.20
            }
        
        # Build WHERE clause for hard filters
        # ChromaDB limitation: can't use multiple operators on same field
        # Solution: Use $and to combine separate conditions
        where_clause = None
        if age_range or gender:
            conditions = []
            if age_range:
                min_age, max_age = age_range
                # Split into two separate conditions
                conditions.append({"age": {"$gte": min_age}})
                conditions.append({"age": {"$lte": max_age}})
            if gender:
                conditions.append({"gender": {"$eq": gender.lower()}})
            
            # Always use $and for multiple conditions
            if len(conditions) > 1:
                where_clause = {"$and": conditions}
            else:
                where_clause = conditions[0]
        
        # Search each collection
        skills_coll = self.get_or_create_skills_collection()
        demo_coll = self.get_or_create_demographics_collection()
        physical_coll = self.get_or_create_physical_collection()
        exp_coll = self.get_or_create_experience_collection()
        
        # Perform searches with filters
        skills_results = skills_coll.query(
            query_embeddings=[role_embeddings['skills']],
            n_results=n_results,
            where=where_clause
        )
        demo_results = demo_coll.query(
            query_embeddings=[role_embeddings['demographics']],
            n_results=n_results,
            where=where_clause
        )
        physical_results = physical_coll.query(
            query_embeddings=[role_embeddings['physical']],
            n_results=n_results,
            where=where_clause
        )
        exp_results = exp_coll.query(
            query_embeddings=[role_embeddings['experience']],
            n_results=n_results,
            where=where_clause
        )
        
        # Combine results with weighted scoring
        candidate_scores = {}
        
        # Helper function to convert distance to similarity
        def distance_to_similarity(distance):
            return 1 / (1 + distance)
        
        # Aggregate scores from each collection
        for collection_name, results, weight in [
            ('skills', skills_results, weights['skills']),
            ('demographics', demo_results, weights['demographics']),
            ('physical', physical_results, weights['physical']),
            ('experience', exp_results, weights['experience'])
        ]:
            if results['ids'] and len(results['ids'][0]) > 0:
                for talent_id, distance, metadata in zip(
                    results['ids'][0],
                    results['distances'][0] if 'distances' in results else [0] * len(results['ids'][0]),
                    results['metadatas'][0]
                ):
                    similarity = distance_to_similarity(distance)
                    
                    if talent_id not in candidate_scores:
                        candidate_scores[talent_id] = {
                            'id': talent_id,
                            'metadata': metadata,
                            'scores': {},
                            'total_score': 0
                        }
                    
                    candidate_scores[talent_id]['scores'][collection_name] = similarity
                    candidate_scores[talent_id]['total_score'] += similarity * weight
        
        # Convert to list and sort by total score
        candidates = list(candidate_scores.values())
        candidates.sort(key=lambda x: x['total_score'], reverse=True)
        
        return candidates
    
    def add_talent_profile(self, talent_id, embedding, metadata):
        """Add a single talent profile to ChromaDB (legacy method)"""
        collection = self.get_or_create_talent_collection()
        collection.add(
            ids=[talent_id],
            embeddings=[embedding],
            metadatas=[metadata]
        )
    
    def add_talent_profiles_batch(self, talent_ids, embeddings, metadatas):
        """Add multiple talent profiles in batch (legacy method)"""
        collection = self.get_or_create_talent_collection()
        collection.add(
            ids=talent_ids,
            embeddings=embeddings,
            metadatas=metadatas
        )
    
    def search_talent(self, query_embedding, n_results=20):
        """Search for similar talent profiles (legacy method)"""
        collection = self.get_or_create_talent_collection()
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
        return results
    
    def get_talent_by_id(self, talent_id):
        """Get a specific talent profile by ID"""
        collection = self.get_or_create_talent_collection()
        result = collection.get(ids=[talent_id])
        return result

# Singleton instance
chroma_client = ChromaDBClient()