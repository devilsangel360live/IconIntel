"""
Vectorizer - AI-powered embedding generation for semantic search
Generates vector representations of icon metadata for similarity matching
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import torch
from sentence_transformers import SentenceTransformer
import pickle
from datetime import datetime


class IconVectorizer:
    """Generates and manages vector embeddings for icons"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = None
        self.embeddings = {}
        self.embedding_dim = 384  # Default for MiniLM
        
    def load_model(self):
        """Lazy-load the embedding model"""
        if self.model is None:
            print(f"🔄 Loading embedding model: {self.model_name}")
            try:
                self.model = SentenceTransformer(self.model_name)
                print("✅ Model loaded successfully!")
            except Exception as e:
                print(f"❌ Error loading model: {e}")
                print("Falling back to basic text processing...")
                self.model = None
    
    def create_text_representation(self, icon: Dict) -> str:
        """Create a comprehensive text representation of an icon for embedding"""
        # Combine filename, caption, and tags into meaningful text
        filename = icon.get('filename', '').replace('.png', '').replace('_', ' ')
        caption = icon.get('caption', '')
        tags = ' '.join(icon.get('tags', []))
        
        # Create rich text representation
        text_parts = [
            filename,
            caption,
            tags,
            f"size {icon.get('dimensions', {}).get('width', 0)}x{icon.get('dimensions', {}).get('height', 0)}"
        ]
        
        return ' '.join(text_parts).lower()
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for given text"""
        if self.model is None:
            # Fallback: simple hash-based vector
            return self._fallback_embedding(text)
        
        try:
            embedding = self.model.encode(text)
            return embedding
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return self._fallback_embedding(text)
    
    def _fallback_embedding(self, text: str) -> np.ndarray:
        """Fallback embedding when model is not available"""
        # Simple hash-based vector generation
        import hashlib
        
        # Create a hash of the text
        text_hash = hashlib.md5(text.encode()).hexdigest()
        
        # Convert hash to numeric values and create a fixed-size vector
        vector = []
        for i in range(0, len(text_hash), 2):
            if len(vector) >= self.embedding_dim:
                break
            hex_pair = text_hash[i:i+2]
            vector.append(int(hex_pair, 16) / 255.0)  # Normalize to 0-1
        
        # Pad or truncate to embedding dimension
        while len(vector) < self.embedding_dim:
            vector.append(0.0)
        
        return np.array(vector[:self.embedding_dim])
    
    def vectorize_icons(self, icons: List[Dict]) -> Dict[str, np.ndarray]:
        """Generate embeddings for all icons"""
        print("🧠 Generating vector embeddings...")
        
        self.load_model()
        
        embeddings = {}
        total_icons = len(icons)
        
        for i, icon in enumerate(icons, 1):
            print(f"Vectorizing {i}/{total_icons}: {icon.get('filename', 'Unknown')}")
            
            # Create text representation
            text_repr = self.create_text_representation(icon)
            
            # Generate embedding
            embedding = self.generate_embedding(text_repr)
            
            # Store with icon ID
            icon_id = icon.get('id', icon.get('hash', str(i)))
            embeddings[icon_id] = {
                'embedding': embedding,
                'text_representation': text_repr,
                'icon_data': icon
            }
        
        self.embeddings = embeddings
        print(f"✅ Generated embeddings for {len(embeddings)} icons")
        return embeddings
    
    def save_embeddings(self, output_dir: str = "data", filename: str = "icon_embeddings.pkl") -> str:
        """Save embeddings to disk"""
        output_path = Path(output_dir) / filename
        output_path.parent.mkdir(exist_ok=True)
        
        # Prepare data for saving
        save_data = {
            'model_name': self.model_name,
            'embedding_dim': self.embedding_dim,
            'generated_at': datetime.now().isoformat(),
            'embeddings': self.embeddings
        }
        
        with open(output_path, 'wb') as f:
            pickle.dump(save_data, f)
        
        print(f"💾 Embeddings saved to: {output_path}")
        return str(output_path)
    
    def load_embeddings(self, filepath: str) -> bool:
        """Load embeddings from disk"""
        try:
            with open(filepath, 'rb') as f:
                data = pickle.load(f)
            
            self.model_name = data.get('model_name', self.model_name)
            self.embedding_dim = data.get('embedding_dim', self.embedding_dim)
            self.embeddings = data.get('embeddings', {})
            
            print(f"📂 Loaded {len(self.embeddings)} embeddings from {filepath}")
            return True
            
        except Exception as e:
            print(f"❌ Error loading embeddings: {e}")
            return False
    
    def find_similar_icons(self, query: str, top_k: int = 10) -> List[Tuple[str, float, Dict]]:
        """Find most similar icons to a text query"""
        if not self.embeddings:
            print("No embeddings available. Please vectorize icons first.")
            return []
        
        # Generate query embedding
        query_embedding = self.generate_embedding(query.lower())
        
        # Calculate similarities
        similarities = []
        for icon_id, data in self.embeddings.items():
            icon_embedding = data['embedding']
            similarity = self._cosine_similarity(query_embedding, icon_embedding)
            similarities.append((icon_id, similarity, data['icon_data']))
        
        # Sort by similarity and return top results
        similarities.sort(key=lambda x: x[1], reverse=True)
        return similarities[:top_k]
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def get_embedding_stats(self) -> Dict:
        """Get statistics about the embeddings"""
        if not self.embeddings:
            return {}
        
        embedding_values = [data['embedding'] for data in self.embeddings.values()]
        embeddings_array = np.array(embedding_values)
        
        return {
            'total_embeddings': len(self.embeddings),
            'embedding_dimension': self.embedding_dim,
            'model_used': self.model_name,
            'mean_vector_norm': float(np.mean([np.linalg.norm(emb) for emb in embedding_values])),
            'std_vector_norm': float(np.std([np.linalg.norm(emb) for emb in embedding_values]))
        }


def vectorize_from_metadata(metadata_path: str, output_dir: str = "data") -> str:
    """Convenience function to vectorize icons from metadata file"""
    print("🚀 Starting Vectorization Pipeline...")
    
    # Load metadata
    with open(metadata_path, 'r') as f:
        metadata = json.load(f)
    
    icons = metadata.get('icons', [])
    if not icons:
        print("No icons found in metadata")
        return None
    
    # Initialize vectorizer
    vectorizer = IconVectorizer()
    
    # Generate embeddings
    vectorizer.vectorize_icons(icons)
    
    # Save embeddings
    embeddings_path = vectorizer.save_embeddings(output_dir)
    
    # Print stats
    stats = vectorizer.get_embedding_stats()
    print(f"\n📊 Embedding Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\n✅ Vectorization complete! Embeddings saved to: {embeddings_path}")
    return embeddings_path


if __name__ == "__main__":
    # Test vectorization
    metadata_path = "data/icon_metadata.json"
    
    if Path(metadata_path).exists():
        embeddings_path = vectorize_from_metadata(metadata_path)
        if embeddings_path:
            print(f"\n🎯 Ready for Phase 2: Database Storage!")
    else:
        print(f"Metadata file not found: {metadata_path}")
        print("Please run icon_processor.py first to generate metadata.") 