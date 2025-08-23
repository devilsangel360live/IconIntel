"""
Custom Vocabulary Updater for Icon Intelligence Portal
Adds custom vocabulary terms and retags icons with enhanced vocabulary
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import Counter
import shutil
from datetime import datetime

class CustomVocabularyUpdater:
    """Updates vocabulary with custom terms and retags icons"""
    
    def __init__(self, 
                 metadata_path: str = "data/enhanced_icon_metadata.json",
                 backup_dir: str = "data/backups"):
        self.metadata_path = Path(metadata_path)
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(exist_ok=True)
        
        # Load current vocabulary
        self.current_vocabulary = self._load_current_vocabulary()
        self.current_synonyms = self._load_current_synonyms()
        
        # Custom additions
        self.custom_vocabulary = {}
        self.custom_synonyms = {}
        
    def _load_current_vocabulary(self) -> Dict[str, List[str]]:
        """Load current vocabulary from enhanced tagger"""
        try:
            from enhanced_icon_tagger import EnhancedIconTagger
            tagger = EnhancedIconTagger()
            return tagger.controlled_vocabulary
        except ImportError:
            print("⚠️  Could not load current vocabulary, using fallback")
            return {
                'healthcare': ['syringe', 'vaccine', 'medical', 'healthcare', 'hospital'],
                'business_finance': ['banking', 'finance', 'money', 'currency', 'investment'],
                'technology': ['computer', 'laptop', 'smartphone', 'cloud', 'internet'],
                'security': ['lock', 'key', 'security', 'protection', 'shield'],
                'communication': ['phone', 'email', 'chat', 'message', 'call'],
                'data_analytics': ['data', 'analytics', 'chart', 'graph', 'statistics'],
                'arrows_direction': ['arrow', 'direction', 'navigation', 'movement'],
                'shapes_geometric': ['circle', 'square', 'triangle', 'star', 'heart'],
                'business_operations': ['office', 'meeting', 'collaboration', 'workflow']
            }
    
    def _load_current_synonyms(self) -> Dict[str, List[str]]:
        """Load current synonyms from enhanced tagger"""
        try:
            from enhanced_icon_tagger import EnhancedIconTagger
            tagger = EnhancedIconTagger()
            return tagger.vocabulary_synonyms
        except ImportError:
            print("⚠️  Could not load current synonyms, using fallback")
            return {
                'syringe': ['injection', 'vaccine', 'medical_needle'],
                'lock': ['padlock', 'security', 'protection'],
                'growth': ['upward_arrow', 'increase', 'progress']
            }
    
    def add_custom_vocabulary(self, 
                             category: str, 
                             terms: List[str], 
                             description: str = "") -> None:
        """Add custom vocabulary terms to a category"""
        if category not in self.custom_vocabulary:
            self.custom_vocabulary[category] = []
        
        # Add new terms
        for term in terms:
            if term not in self.custom_vocabulary[category]:
                self.custom_vocabulary[category].append(term)
        
        print(f"✅ Added {len(terms)} terms to '{category}' category")
        print(f"   Terms: {', '.join(terms)}")
        if description:
            print(f"   Description: {description}")
    
    def add_custom_synonyms(self, 
                           main_term: str, 
                           synonyms: List[str]) -> None:
        """Add custom synonyms for terms"""
        self.custom_synonyms[main_term] = synonyms
        print(f"✅ Added {len(synonyms)} synonyms for '{main_term}'")
        print(f"   Synonyms: {', '.join(synonyms)}")
    
    def add_custom_category(self, 
                           category_name: str, 
                           terms: List[str], 
                           description: str = "") -> None:
        """Add a completely new category with terms"""
        self.custom_vocabulary[category_name] = terms
        print(f"✅ Created new category '{category_name}' with {len(terms)} terms")
        print(f"   Terms: {', '.join(terms)}")
        if description:
            print(f"   Description: {description}")
    
    def get_enhanced_vocabulary(self) -> Dict[str, List[str]]:
        """Get the enhanced vocabulary combining current and custom terms"""
        enhanced = {}
        
        # Start with current vocabulary
        for category, terms in self.current_vocabulary.items():
            enhanced[category] = terms.copy()
        
        # Add custom vocabulary
        for category, terms in self.custom_vocabulary.items():
            if category in enhanced:
                # Extend existing category
                enhanced[category].extend(terms)
                # Remove duplicates
                enhanced[category] = list(set(enhanced[category]))
            else:
                # New category
                enhanced[category] = terms
        
        return enhanced
    
    def get_enhanced_synonyms(self) -> Dict[str, List[str]]:
        """Get enhanced synonyms combining current and custom"""
        enhanced = self.current_synonyms.copy()
        enhanced.update(self.custom_synonyms)
        return enhanced
    
    def backup_current_metadata(self) -> str:
        """Create backup of current metadata"""
        if not self.metadata_path.exists():
            print("⚠️  No current metadata to backup")
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = self.backup_dir / f"enhanced_icon_metadata_{timestamp}.json"
        
        shutil.copy2(self.metadata_path, backup_path)
        print(f"✅ Current metadata backed up to: {backup_path}")
        return str(backup_path)
    
    def create_enhanced_tagger_file(self, output_path: str = "enhanced_icon_tagger_custom.py") -> str:
        """Create an enhanced tagger file with custom vocabulary"""
        
        enhanced_vocab = self.get_enhanced_vocabulary()
        enhanced_synonyms = self.get_enhanced_synonyms()
        
        # Create the enhanced tagger content
        tagger_content = f'''"""
Enhanced Icon Tagger with Custom Vocabulary
Generated by CustomVocabularyUpdater
Custom vocabulary added: {len(self.custom_vocabulary)} categories, {sum(len(terms) for terms in self.custom_vocabulary.values())} terms
"""

import os
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re
from datetime import datetime
import numpy as np
from PIL import Image
import torch
from sentence_transformers import SentenceTransformer
from sklearn.cluster import KMeans
from sklearn.metrics.pairwise import cosine_similarity
import open_clip

class EnhancedIconTaggerCustom:
    """Enhanced icon tagger with custom vocabulary"""
    
    def __init__(self, icons_dir: str = "icons", output_dir: str = "data"):
        self.icons_dir = Path(icons_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Device setup
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {{self.device}}")
        
        # Initialize models
        self.clip_model = None
        self.clip_preprocess = None
        self.sentence_model = None
        
        self._initialize_models()
        
        # Enhanced vocabulary with custom terms
        self.controlled_vocabulary = {json.dumps(enhanced_vocab, indent=8)}
        
        # Enhanced synonyms with custom terms
        self.vocabulary_synonyms = {json.dumps(enhanced_synonyms, indent=8)}
        
        # All vocabulary terms with synonyms for CLIP scoring
        self.all_vocabulary_terms = self._get_all_vocabulary_terms()
        
        # CLIP text embeddings cache
        self.text_embeddings_cache = {{}}
        
    def _initialize_models(self):
        """Initialize CLIP and sentence transformer models"""
        try:
            # Initialize OpenCLIP
            print("Initializing OpenCLIP model...")
            self.clip_model, self.clip_preprocess, _ = open_clip.create_model_and_transforms(
                'ViT-L-14', pretrained='openai'
            )
            self.clip_model = self.clip_model.to(self.device)
            print("OpenCLIP model loaded successfully!")
            
            # Initialize sentence transformer
            print("Initializing sentence transformer...")
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("Sentence transformer loaded successfully!")
            
        except Exception as e:
            print(f"Failed to load models: {{e}}")
            raise
    
    def _get_all_vocabulary_terms(self) -> List[str]:
        """Get all vocabulary terms including synonyms"""
        all_terms = []
        
        # Add main vocabulary terms
        for category, terms in self.controlled_vocabulary.items():
            all_terms.extend(terms)
        
        # Add synonyms
        for term, synonyms in self.vocabulary_synonyms.items():
            all_terms.extend(synonyms)
        
        # Remove duplicates and return
        return list(set(all_terms))
    
    def tag_icon(self, icon_path: str) -> Optional[Dict]:
        """Tag a single icon with enhanced vocabulary"""
        # This is a simplified version - you can copy the full implementation
        # from your existing enhanced_icon_tagger.py
        pass
    
    def process_all_icons(self) -> List[Dict]:
        """Process all icons with enhanced custom vocabulary"""
        # This is a simplified version - you can copy the full implementation
        # from your existing enhanced_icon_tagger.py
        pass

# Custom vocabulary summary
CUSTOM_VOCABULARY_SUMMARY = {{
    "total_categories": {len(enhanced_vocab)},
    "total_terms": {sum(len(terms) for terms in enhanced_vocab.values())},
    "custom_categories": {list(self.custom_vocabulary.keys())},
    "custom_terms_added": {sum(len(terms) for terms in self.custom_vocabulary.values())},
    "generated_at": "{datetime.now().isoformat()}"
}}

if __name__ == "__main__":
    print("Enhanced Icon Tagger with Custom Vocabulary")
    print("=" * 60)
    print(f"Total categories: {{len(enhanced_vocab)}}")
    print(f"Total terms: {{sum(len(terms) for terms in enhanced_vocab.values())}}")
    print(f"Custom categories: {{', '.join(self.custom_vocabulary.keys())}}")
    print(f"Custom terms added: {{sum(len(terms) for terms in self.custom_vocabulary.values())}}")
'''
        
        # Write the enhanced tagger file
        with open(output_path, 'w') as f:
            f.write(tagger_content)
        
        print(f"✅ Enhanced tagger file created: {output_path}")
        return output_path
    
    def retag_icons_with_custom_vocabulary(self) -> str:
        """Retag all icons using the enhanced vocabulary"""
        print("Retagging icons with custom vocabulary...")
        
        # Create backup
        backup_path = self.backup_current_metadata()
        
        try:
            # Import the existing working enhanced tagger
            from enhanced_icon_tagger import EnhancedIconTagger
            
            # Create instance with custom vocabulary
            tagger = EnhancedIconTagger()
            
            # Update the tagger's vocabulary with our custom terms
            enhanced_vocab = self.get_enhanced_vocabulary()
            enhanced_synonyms = self.get_enhanced_synonyms()
            
            # Replace the tagger's vocabulary
            tagger.controlled_vocabulary = enhanced_vocab
            tagger.vocabulary_synonyms = enhanced_synonyms
            
            # Update all vocabulary terms for CLIP scoring
            tagger.all_vocabulary_terms = self._get_all_vocabulary_terms_for_tagger(tagger)
            
            print(f"Enhanced vocabulary loaded: {len(tagger.all_vocabulary_terms)} terms")
            print(f"Custom categories: {', '.join(self.custom_vocabulary.keys())}")
            
            # Process all icons using the existing working tagger
            icons = tagger.process_all_icons()
            
            if not icons:
                print("Error: No icons were processed")
                return ""
            
            # Save results
            output_path = f"data/enhanced_icon_metadata_custom_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            metadata = {
                'generated_at': datetime.now().isoformat(),
                'total_icons': len(icons),
                'tagging_method': 'enhanced_clip_vocabulary_custom',
                'models_used': ['OpenCLIP-ViT-L-14', 'SentenceTransformer'],
                'device_used': tagger.device,
                'vocabulary_size': len(tagger.all_vocabulary_terms),
                'categories': list(tagger.controlled_vocabulary.keys()),
                'custom_vocabulary_added': self.custom_vocabulary,
                'custom_synonyms_added': self.custom_synonyms,
                'enhanced_features': [
                    'Custom vocabulary integration',
                    'Enhanced controlled vocabulary',
                    'CLIP semantic similarity',
                    'Color palette extraction',
                    'Filename hint analysis',
                    'Ensemble tag selection',
                    'Category classification'
                ],
                'icons': icons
            }
            
            with open(output_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            print(f"Icons retagged with custom vocabulary!")
            print(f"Results saved to: {output_path}")
            print(f"Processed {len(icons)} icons")
            print(f"Enhanced vocabulary: {len(tagger.all_vocabulary_terms)} terms")
            
            return output_path
            
        except Exception as e:
            print(f"Error during retagging: {e}")
            return ""
    
    def _get_all_vocabulary_terms_for_tagger(self, tagger) -> List[str]:
        """Get all vocabulary terms including synonyms for the tagger"""
        all_terms = []
        
        # Add main vocabulary terms
        for category, terms in tagger.controlled_vocabulary.items():
            all_terms.extend(terms)
        
        # Add synonyms
        for term, synonyms in tagger.vocabulary_synonyms.items():
            all_terms.extend(synonyms)
        
        # Remove duplicates and return
        return list(set(all_terms))
    
    def show_vocabulary_summary(self):
        """Show summary of current and custom vocabulary"""
        enhanced_vocab = self.get_enhanced_vocabulary()
        enhanced_synonyms = self.get_enhanced_synonyms()
        
        print("Vocabulary Summary")
        print("=" * 50)
        print(f"Original categories: {len(self.current_vocabulary)}")
        print(f"Original terms: {sum(len(terms) for terms in self.current_vocabulary.values())}")
        print(f"Custom categories: {len(self.custom_vocabulary)}")
        print(f"Custom terms added: {sum(len(terms) for terms in self.custom_vocabulary.values())}")
        print(f"Enhanced categories: {len(enhanced_vocab)}")
        print(f"Enhanced terms: {sum(len(terms) for terms in enhanced_vocab.values())}")
        print(f"Enhanced synonyms: {len(enhanced_synonyms)}")
        
        print("\nCustom Categories Added:")
        for category, terms in self.custom_vocabulary.items():
            print(f"   {category}: {len(terms)} terms")
            print(f"      {', '.join(terms[:5])}{'...' if len(terms) > 5 else ''}")
        
        print("\nCustom Synonyms Added:")
        for term, synonyms in self.custom_synonyms.items():
            print(f"   {term}: {', '.join(synonyms)}")

def main():
    """Main function to demonstrate custom vocabulary addition"""
    print("Custom Vocabulary Updater")
    print("=" * 50)
    
    updater = CustomVocabularyUpdater()
    
    # Example: Add custom vocabulary
    print("\nAdding custom vocabulary...")
    
    # Add terms to existing categories
    updater.add_custom_vocabulary(
        category="technology",
        terms=["artificial_intelligence", "machine_learning", "blockchain", "cybersecurity"],
        description="Modern technology terms for better icon classification"
    )
    
    updater.add_custom_vocabulary(
        category="business_finance", 
        terms=["startup", "entrepreneur", "venture_capital", "compliance"],
        description="Business and finance terms for consultant presentations"
    )
    
    # Add new category
    updater.add_custom_category(
        category_name="transportation",
        terms=["car", "bus", "train", "plane", "ship", "logistics", "delivery"],
        description="Transportation and logistics icons"
    )
    
    # Add synonyms
    updater.add_custom_synonyms("startup", ["new_business", "emerging_company", "innovator"])
    updater.add_custom_synonyms("artificial_intelligence", ["AI", "machine_intelligence", "smart_system"])
    
    # Show summary
    updater.show_vocabulary_summary()
    
    # Ask user if they want to retag
    print("\nReady to retag icons with custom vocabulary!")
    print("Run: updater.retag_icons_with_custom_vocabulary() to retag all 600 icons")
    
    return updater

if __name__ == "__main__":
    main()
