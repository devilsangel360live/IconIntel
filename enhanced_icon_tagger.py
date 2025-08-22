"""
Enhanced Icon Tagger - Combines controlled vocabulary with CLIP scoring
Implements the recommended approach: vocabulary + CLIP scoring + ensemble methods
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


class EnhancedIconTagger:
    """Enhanced icon tagger using controlled vocabulary + CLIP scoring"""
    
    def __init__(self, icons_dir: str = "icons", output_dir: str = "data"):
        self.icons_dir = Path(icons_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Device setup
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Using device: {self.device}")
        
        # Initialize models
        self.clip_model = None
        self.clip_preprocess = None
        self.sentence_model = None
        
        self._initialize_models()
        
        # Controlled vocabulary for business/icon domains
        self.controlled_vocabulary = self._build_controlled_vocabulary()
        
        # Synonyms for each vocabulary term
        self.vocabulary_synonyms = self._build_vocabulary_synonyms()
        
        # All vocabulary terms with synonyms for CLIP scoring
        self.all_vocabulary_terms = self._get_all_vocabulary_terms()
        
        # CLIP text embeddings cache
        self.text_embeddings_cache = {}
        
    def _initialize_models(self):
        """Initialize CLIP and sentence transformer models"""
        try:
            # Initialize OpenCLIP (more flexible than original CLIP)
            print("🔄 Initializing OpenCLIP model...")
            self.clip_model, self.clip_preprocess, _ = open_clip.create_model_and_transforms(
                'ViT-L-14', pretrained='openai'
            )
            self.clip_model = self.clip_model.to(self.device)
            print("✅ OpenCLIP model loaded successfully!")
            
            # Initialize sentence transformer for text embeddings
            print("🔄 Initializing sentence transformer...")
            self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
            print("✅ Sentence transformer loaded successfully!")
            
        except Exception as e:
            print(f"❌ Failed to load models: {e}")
            print("💡 Install with: pip install open_clip_torch sentence-transformers")
            raise
    
    def _build_controlled_vocabulary(self) -> Dict[str, List[str]]:
        """Build controlled vocabulary for business/icon domains"""
        return {
            'healthcare': [
                'syringe', 'vaccine', 'injection', 'needle', 'medical', 'healthcare',
                'hospital', 'doctor', 'nurse', 'medicine', 'pill', 'heart', 'cross',
                'ambulance', 'stethoscope', 'thermometer', 'bandage', 'first_aid'
            ],
            'business_finance': [
                'banking', 'finance', 'money', 'currency', 'dollar', 'euro', 'investment',
                'portfolio', 'trading', 'stocks', 'chart', 'graph', 'growth', 'profit',
                'accounting', 'calculator', 'credit_card', 'wallet', 'piggy_bank'
            ],
            'technology': [
                'computer', 'laptop', 'smartphone', 'tablet', 'server', 'database',
                'cloud', 'internet', 'wifi', 'bluetooth', 'usb', 'code', 'programming',
                'software', 'app', 'website', 'email', 'chat', 'social_media'
            ],
            'security': [
                'lock', 'key', 'padlock', 'security', 'protection', 'safe', 'secure',
                'shield', 'guard', 'alarm', 'camera', 'surveillance', 'firewall',
                'encryption', 'password', 'authentication', 'biometric'
            ],
            'communication': [
                'phone', 'email', 'chat', 'message', 'notification', 'call', 'video',
                'conference', 'meeting', 'presentation', 'document', 'file', 'folder',
                'upload', 'download', 'share', 'link', 'network'
            ],
            'design_creative': [
                'design', 'creative', 'art', 'paint', 'brush', 'palette', 'color',
                'typography', 'font', 'layout', 'template', 'mockup', 'prototype',
                'illustration', 'icon', 'logo', 'brand', 'visual'
            ],
            'data_analytics': [
                'data', 'analytics', 'chart', 'graph', 'bar', 'line', 'pie', 'statistics',
                'dashboard', 'report', 'metrics', 'kpi', 'trend', 'insight', 'visualization',
                'database', 'spreadsheet', 'table', 'filter', 'search'
            ],
            'arrows_direction': [
                'arrow', 'arrow_up', 'arrow_down', 'arrow_left', 'arrow_right',
                'arrow_forward', 'arrow_back', 'arrow_next', 'arrow_previous',
                'direction', 'navigation', 'move', 'scroll', 'slide'
            ],
            'shapes_geometric': [
                'circle', 'square', 'triangle', 'rectangle', 'diamond', 'hexagon',
                'star', 'heart', 'plus', 'minus', 'checkmark', 'x_mark', 'dot',
                'line', 'curve', 'angle', 'corner', 'border'
            ],
            'business_operations': [
                'office', 'workplace', 'meeting', 'presentation', 'collaboration',
                'team', 'project', 'task', 'deadline', 'calendar', 'schedule',
                'workflow', 'process', 'automation', 'efficiency', 'productivity'
            ]
        }
    
    def _build_vocabulary_synonyms(self) -> Dict[str, List[str]]:
        """Build synonyms for each vocabulary term"""
        return {
            'syringe': ['injection', 'vaccine', 'medical_needle', 'shot', 'medicine_delivery'],
            'lock': ['padlock', 'security', 'closed_lock', 'protection', 'secure'],
            'growth': ['upward_arrow', 'increase', 'trending_up', 'progress', 'improvement'],
            'chart': ['graph', 'data_visualization', 'analytics', 'statistics', 'report'],
            'cloud': ['online', 'internet', 'web', 'digital', 'virtual'],
            'key': ['unlock', 'access', 'password', 'authentication', 'security'],
            'arrow': ['direction', 'navigation', 'movement', 'pointer', 'indicator'],
            'phone': ['telephone', 'mobile', 'smartphone', 'call', 'communication'],
            'computer': ['pc', 'laptop', 'desktop', 'machine', 'device'],
            'heart': ['love', 'care', 'health', 'emotion', 'feeling'],
            'star': ['favorite', 'rating', 'quality', 'excellence', 'achievement'],
            'dollar': ['money', 'currency', 'finance', 'wealth', 'payment'],
            'building': ['office', 'company', 'corporate', 'structure', 'facility'],
            'car': ['vehicle', 'automobile', 'transport', 'travel', 'mobility'],
            'book': ['document', 'text', 'reading', 'knowledge', 'education'],
            'clock': ['time', 'schedule', 'deadline', 'duration', 'temporal'],
            'checkmark': ['success', 'complete', 'done', 'approved', 'verified'],
            'warning': ['alert', 'caution', 'danger', 'attention', 'notice']
        }
    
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
    
    def _preprocess_image_for_clip(self, image_path: str) -> torch.Tensor:
        """Preprocess image for CLIP model"""
        try:
            image = Image.open(image_path).convert('RGB')
            
            # Ensure solid background for transparent PNGs
            if image.mode == 'RGBA':
                # Create white background
                background = Image.new('RGB', image.size, (255, 255, 255))
                background.paste(image, mask=image.split()[-1])  # Use alpha channel as mask
                image = background
            
            # Resize to CLIP input size
            image = image.resize((224, 224))
            
            # Apply CLIP preprocessing
            image_tensor = self.clip_preprocess(image).unsqueeze(0).to(self.device)
            return image_tensor
            
        except Exception as e:
            print(f"Image preprocessing failed: {e}")
            return None
    
    def _get_clip_text_embeddings(self, text_terms: List[str]) -> torch.Tensor:
        """Get CLIP text embeddings for vocabulary terms"""
        if not text_terms:
            return None
        
        # Use cached embeddings if available
        cache_key = tuple(sorted(text_terms))
        if cache_key in self.text_embeddings_cache:
            return self.text_embeddings_cache[cache_key]
        
        try:
            # Prepare text with icon-specific prompts
            icon_prompts = [f"an icon of {term}" for term in text_terms]
            icon_prompts.extend([f"a flat vector pictogram of {term}" for term in text_terms])
            
            # Tokenize and encode
            text_tokens = open_clip.tokenize(icon_prompts).to(self.device)
            
            with torch.no_grad():
                text_features = self.clip_model.encode_text(text_tokens)
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
            
            # Cache the embeddings
            self.text_embeddings_cache[cache_key] = text_features
            
            return text_features
            
        except Exception as e:
            print(f"Text embedding generation failed: {e}")
            return None
    
    def _score_vocabulary_with_clip(self, image_tensor: torch.Tensor, 
                                   text_embeddings: torch.Tensor, 
                                   text_terms: List[str]) -> List[Tuple[str, float]]:
        """Score vocabulary terms using CLIP similarity"""
        try:
            with torch.no_grad():
                # Get image features
                image_features = self.clip_model.encode_image(image_tensor)
                image_features = image_features / image_features.norm(dim=-1, keepdim=True)
                
                # Calculate similarities
                similarities = (100.0 * image_features @ text_embeddings.T).squeeze()
                
                # Create term-score pairs
                term_scores = []
                for i, term in enumerate(text_terms):
                    score = float(similarities[i])
                    term_scores.append((term, score))
                
                # Sort by score (descending)
                term_scores.sort(key=lambda x: x[1], reverse=True)
                
                return term_scores
                
        except Exception as e:
            print(f"CLIP scoring failed: {e}")
            return []
    
    def _extract_color_palette(self, image_path: str) -> List[str]:
        """Extract color palette from image"""
        try:
            image = Image.open(image_path).convert('RGB')
            
            # Resize for faster processing
            image = image.resize((100, 100))
            
            # Convert to numpy array
            pixels = np.array(image).reshape(-1, 3)
            
            # Use K-means to find dominant colors
            kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
            kmeans.fit(pixels)
            
            # Get dominant colors
            colors = kmeans.cluster_centers_.astype(int)
            
            # Convert to color names
            color_names = []
            for color in colors:
                r, g, b = color
                if r > 200 and g > 200 and b > 200:
                    color_names.append('white')
                elif r < 50 and g < 50 and b < 50:
                    color_names.append('black')
                elif r > 200 and g < 100 and b < 100:
                    color_names.append('red')
                elif r < 100 and g > 200 and b < 100:
                    color_names.append('green')
                elif r < 100 and g < 100 and b > 200:
                    color_names.append('blue')
                elif r > 200 and g > 200 and b < 100:
                    color_names.append('yellow')
                elif r > 200 and g < 100 and b > 200:
                    color_names.append('purple')
                elif r < 100 and g > 200 and b > 200:
                    color_names.append('cyan')
                elif r > 200 and g < 200 and b < 200:
                    color_names.append('orange')
                else:
                    color_names.append('gray')
            
            return list(set(color_names))  # Remove duplicates
            
        except Exception as e:
            print(f"Color extraction failed: {e}")
            return []
    
    def _extract_filename_hints(self, filename: str) -> List[str]:
        """Extract potential tags from filename"""
        hints = []
        
        # Clean filename
        clean_name = re.sub(r'[._-]', ' ', filename.lower())
        clean_name = re.sub(r'\.png$', '', clean_name)
        words = clean_name.split()
        
        # Check if words match vocabulary terms
        for word in words:
            if word in self.all_vocabulary_terms:
                hints.append(word)
        
        # Check for category indicators
        if any(cat in filename.lower() for cat in ['health', 'medical', 'doctor']):
            hints.append('healthcare')
        if any(cat in filename.lower() for cat in ['bank', 'finance', 'money']):
            hints.append('business_finance')
        if any(cat in filename.lower() for cat in ['tech', 'computer', 'digital']):
            hints.append('technology')
        if any(cat in filename.lower() for cat in ['lock', 'security', 'safe']):
            hints.append('security')
        
        return list(set(hints))
    
    def tag_icon(self, icon_path: Path) -> Dict:
        """Tag a single icon using the enhanced pipeline"""
        try:
            # Get file stats
            stat = icon_path.stat()
            
            # Calculate file hash
            with open(icon_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            
            filename = icon_path.name
            
            # Step 1: Extract filename hints
            filename_hints = self._extract_filename_hints(filename)
            
            # Step 2: Preprocess image for CLIP
            image_tensor = self._preprocess_image_for_clip(str(icon_path))
            if image_tensor is None:
                return None
            
            # Step 3: Get CLIP text embeddings for vocabulary
            text_embeddings = self._get_clip_text_embeddings(self.all_vocabulary_terms)
            if text_embeddings is None:
                return None
            
            # Step 4: Score vocabulary terms with CLIP
            term_scores = self._score_vocabulary_with_clip(
                image_tensor, text_embeddings, self.all_vocabulary_terms
            )
            
            # Step 5: Filter high-confidence tags
            high_confidence_threshold = 0.28
            high_confidence_tags = [
                term for term, score in term_scores 
                if score >= high_confidence_threshold
            ][:8]  # Top 8 tags
            
            # Step 6: Extract color palette
            color_tags = self._extract_color_palette(str(icon_path))
            
            # Step 7: Ensemble final tags
            final_tags = []
            
            # Add high-confidence CLIP tags
            final_tags.extend(high_confidence_tags[:5])
            
            # Add filename hints if they're in high-confidence tags
            for hint in filename_hints:
                if hint in high_confidence_tags and hint not in final_tags:
                    final_tags.append(hint)
            
            # Add color tags
            final_tags.extend(color_tags[:3])
            
            # Add category tags based on high-confidence terms
            category_tags = []
            for term in high_confidence_tags[:3]:
                for category, terms in self.controlled_vocabulary.items():
                    if term in terms and category not in category_tags:
                        category_tags.append(category)
                        break
            
            final_tags.extend(category_tags[:2])
            
            # Remove duplicates and limit total tags
            final_tags = list(set(final_tags))[:10]
            
            # Generate caption
            caption = self._generate_caption(filename, final_tags, high_confidence_tags)
            
            return {
                'id': file_hash,
                'filename': filename,
                'path': str(icon_path),
                'caption': caption,
                'tags': final_tags,
                'clip_scores': {term: score for term, score in term_scores[:10]},
                'high_confidence_tags': high_confidence_tags,
                'filename_hints': filename_hints,
                'color_tags': color_tags,
                'category_tags': category_tags,
                'dimensions': {'width': 64, 'height': 64},  # Placeholder
                'format': 'PNG',
                'file_size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'hash': file_hash,
                'tagging_method': 'enhanced_clip_vocabulary'
            }
                
        except Exception as e:
            print(f"Error tagging {icon_path}: {e}")
            return None
    
    def _generate_caption(self, filename: str, final_tags: List[str], 
                          high_confidence_tags: List[str]) -> str:
        """Generate descriptive caption for the icon"""
        clean_name = re.sub(r'[._-]', ' ', filename.lower())
        clean_name = re.sub(r'\.png$', '', clean_name)
        
        caption_parts = []
        
        # Add top category
        if high_confidence_tags:
            top_tag = high_confidence_tags[0]
            caption_parts.append(f"Icon of {top_tag}")
        
        # Add visual description
        if len(high_confidence_tags) > 1:
            visual_tags = high_confidence_tags[1:3]
            caption_parts.append(f"with {', '.join(visual_tags)}")
        
        # Add filename context
        caption_parts.append(f"- {clean_name.replace('_', ' ').title()}")
        
        return ' '.join(caption_parts)
    
    def process_all_icons(self) -> List[Dict]:
        """Process all icons with enhanced tagging"""
        if not self.icons_dir.exists():
            print(f"Icons directory {self.icons_dir} not found.")
            return []
        
        png_files = list(self.icons_dir.glob("*.png"))
        if not png_files:
            print(f"No PNG files found in {self.icons_dir}")
            return []
        
        print(f"Found {len(png_files)} PNG icons to process with enhanced tagging...")
        print("Using: Controlled vocabulary + CLIP scoring + Ensemble methods")
        
        processed_icons = []
        for i, icon_path in enumerate(png_files, 1):
            if i % 25 == 0:
                print(f"Processing {i}/{len(png_files)} icons...")
            
            result = self.tag_icon(icon_path)
            if result:
                processed_icons.append(result)
        
        print(f"Successfully processed {len(processed_icons)} icons with enhanced tagging")
        return processed_icons
    
    def save_enhanced_metadata(self, icons: List[Dict], 
                              filename: str = "enhanced_icon_metadata.json") -> str:
        """Save enhanced metadata to JSON file"""
        output_path = self.output_dir / filename
        
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'total_icons': len(icons),
            'tagging_method': 'enhanced_clip_vocabulary',
            'models_used': ['OpenCLIP-ViT-L-14', 'SentenceTransformer'],
            'device_used': self.device,
            'vocabulary_size': len(self.all_vocabulary_terms),
            'categories': list(self.controlled_vocabulary.keys()),
            'enhanced_features': [
                'Controlled vocabulary scoring',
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
        
        print(f"Enhanced metadata saved to {output_path}")
        return str(output_path)
    
    def run_enhanced_tagging_pipeline(self) -> str:
        """Run the complete enhanced tagging pipeline"""
        print("🚀 Starting Enhanced Icon Tagging Pipeline...")
        print("📋 Features: Controlled vocabulary + CLIP scoring + Ensemble methods")
        print("🎯 Goal: Accurate, domain-specific icon tagging")
        
        # Process all icons
        icons = self.process_all_icons()
        if not icons:
            return None
        
        # Save enhanced metadata
        metadata_path = self.save_enhanced_metadata(icons)
        
        # Print summary
        print("\n✅ Enhanced Tagging Pipeline Complete!")
        print(f"📊 Processed {len(icons)} icons")
        print(f"🏷️  Average tags per icon: {np.mean([len(icon['tags']) for icon in icons]):.1f}")
        print(f"💾 Enhanced metadata saved to: {metadata_path}")
        
        return metadata_path


def install_enhanced_dependencies():
    """Install enhanced tagging dependencies"""
    print("Installing enhanced tagging dependencies...")
    try:
        import subprocess
        subprocess.check_call(["pip", "install", "open_clip_torch", "scikit-learn"])
        print("✅ Enhanced dependencies installed successfully!")
    except Exception as e:
        print(f"❌ Failed to install dependencies: {e}")
        print("💡 Try: pip install open_clip_torch scikit-learn")


if __name__ == "__main__":
    # Check if required packages are available
    try:
        import open_clip
        import sklearn
        print("✅ All required packages are available!")
    except ImportError:
        print("❌ Missing required packages. Installing...")
        install_enhanced_dependencies()
        try:
            import open_clip
            import sklearn
            print("✅ Dependencies installed successfully!")
        except ImportError:
            print("❌ Installation failed. Please install manually.")
            exit(1)
    
    # Test the enhanced tagger
    try:
        tagger = EnhancedIconTagger()
        metadata_path = tagger.run_enhanced_tagging_pipeline()
        
        if metadata_path:
            print(f"\n🎉 Enhanced tagging system ready!")
            print(f"🔍 Now provides accurate, domain-specific icon tags!")
        else:
            print("\n❌ No icons found. Please add PNG files to the 'icons/' folder.")
            
    except Exception as e:
        print(f"❌ Enhanced tagging failed: {e}")
        print("💡 Check your setup and try again.") 