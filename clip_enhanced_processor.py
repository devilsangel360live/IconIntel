"""
CLIP-Enhanced Icon Processor - Uses OpenAI's CLIP model for advanced image understanding
Generates semantic tags and descriptions using state-of-the-art vision-language models
"""

import os
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re
from datetime import datetime
import numpy as np
import cv2
from PIL import Image
import torch
import clip
from sklearn.cluster import KMeans


class CLIPEnhancedProcessor:
    """Enhanced processor using CLIP for advanced image understanding"""
    
    def __init__(self, icons_dir: str = "icons", output_dir: str = "data"):
        self.icons_dir = Path(icons_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Initialize CLIP model
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model, self.preprocess = None, None
        self.clip_available = False
        
        # Business-specific prompts for CLIP
        self.business_prompts = [
            "a business icon", "a professional symbol", "a corporate logo",
            "a financial icon", "a technology symbol", "a healthcare icon",
            "a security symbol", "a data visualization", "a process diagram",
            "a communication icon", "a growth symbol", "a success icon",
            "a collaboration icon", "an innovation symbol", "a quality icon"
        ]
        
        # Shape and style prompts
        self.visual_prompts = [
            "a circular icon", "a square icon", "a triangular icon", "a shield icon",
            "a flat design", "a 3D icon", "a minimalist icon", "a detailed icon",
            "an outline icon", "a filled icon", "a gradient icon", "a colorful icon",
            "a monochrome icon", "a modern icon", "a classic icon"
        ]
        
        # Object-specific prompts
        self.object_prompts = [
            "a dollar sign", "a heart symbol", "a star icon", "a lock icon",
            "a key symbol", "a building icon", "a car icon", "a phone icon",
            "a computer icon", "a book icon", "a clock icon", "a chart icon",
            "an arrow icon", "a checkmark", "a warning symbol"
        ]
        
        # Initialize CLIP
        self._initialize_clip()
        
        # Enhanced business vocabulary
        self.business_terms = {
            'banking': ['banking', 'bank', 'finance', 'money', 'currency'],
            'business': ['business', 'corporate', 'office', 'work', 'enterprise'],
            'healthcare': ['healthcare', 'health', 'medical', 'hospital', 'doctor'],
            'investment': ['investment', 'invest', 'portfolio', 'trading', 'stocks'],
            'retail': ['retail', 'shopping', 'commerce', 'store', 'ecommerce'],
            'technology': ['tech', 'digital', 'computer', 'software', 'app'],
            'security': ['security', 'protection', 'safe', 'secure', 'lock'],
            'social': ['social', 'media', 'network', 'community', 'connection'],
            'web': ['web', 'development', 'website', 'internet', 'online'],
            'design': ['design', 'creative', 'art', 'visual', 'graphic'],
            'data': ['data', 'analytics', 'information', 'database', 'chart'],
            'science': ['science', 'research', 'laboratory', 'experiment', 'discovery'],
            'media': ['media', 'entertainment', 'content', 'video', 'audio'],
            'programming': ['programming', 'coding', 'development', 'software', 'code'],
            'marketing': ['marketing', 'advertising', 'promotion', 'brand', 'campaign'],
            'office': ['office', 'workplace', 'business', 'professional', 'corporate']
        }
    
    def _initialize_clip(self):
        """Initialize CLIP model"""
        try:
            print(f"🔄 Initializing CLIP model on {self.device}...")
            self.model, self.preprocess = clip.load("ViT-B/32", device=self.device)
            self.clip_available = True
            print("✅ CLIP model loaded successfully!")
            
            # Move model to device
            self.model = self.model.to(self.device)
            
        except Exception as e:
            print(f"❌ Failed to load CLIP model: {e}")
            print("💡 Install with: pip install ftfy regex clip")
            self.clip_available = False
    
    def analyze_image_with_clip(self, image_path: str) -> Dict:
        """Analyze image using CLIP for semantic understanding"""
        if not self.clip_available:
            return self._fallback_clip_analysis()
        
        try:
            # Load and preprocess image
            image = Image.open(image_path).convert('RGB')
            image_input = self.preprocess(image).unsqueeze(0).to(self.device)
            
            # Prepare all prompts
            all_prompts = self.business_prompts + self.visual_prompts + self.object_prompts
            
            # Encode text prompts
            text_inputs = clip.tokenize(all_prompts).to(self.device)
            
            # Get image and text features
            with torch.no_grad():
                image_features = self.model.encode_image(image_input)
                text_features = self.model.encode_text(text_inputs)
                
                # Normalize features
                image_features = image_features / image_features.norm(dim=-1, keepdim=True)
                text_features = text_features / text_features.norm(dim=-1, keepdim=True)
                
                # Calculate similarities
                similarities = (100.0 * image_features @ text_features.T).squeeze()
                
                # Get top matches
                top_indices = similarities.argsort(descending=True)[:10]
                top_scores = similarities[top_indices]
                top_prompts = [all_prompts[i] for i in top_indices]
            
            # Categorize results
            business_matches = []
            visual_matches = []
            object_matches = []
            
            for i, (prompt, score) in enumerate(zip(top_prompts, top_scores)):
                score_value = float(score)
                
                if prompt in self.business_prompts:
                    business_matches.append({'prompt': prompt, 'score': score_value})
                elif prompt in self.visual_prompts:
                    visual_matches.append({'prompt': prompt, 'score': score_value})
                elif prompt in self.object_prompts:
                    object_matches.append({'prompt': prompt, 'score': score_value})
            
            # Generate semantic tags
            semantic_tags = self._generate_semantic_tags(business_matches, visual_matches, object_matches)
            
            return {
                'clip_analysis': {
                    'business_matches': business_matches[:5],
                    'visual_matches': visual_matches[:5],
                    'object_matches': object_matches[:5],
                    'top_overall_matches': [
                        {'prompt': prompt, 'score': float(score)} 
                        for prompt, score in zip(top_prompts[:5], top_scores[:5])
                    ]
                },
                'semantic_tags': semantic_tags,
                'analysis_method': 'clip_vit_b_32',
                'confidence': 'high' if len(semantic_tags) > 3 else 'medium'
            }
            
        except Exception as e:
            print(f"CLIP analysis failed: {e}")
            return self._fallback_clip_analysis()
    
    def _generate_semantic_tags(self, business_matches: List, visual_matches: List, object_matches: List) -> List[str]:
        """Generate semantic tags from CLIP matches"""
        tags = []
        
        # Extract business concepts
        for match in business_matches:
            prompt = match['prompt'].lower()
            if 'business' in prompt:
                tags.append('business')
            elif 'financial' in prompt:
                tags.append('finance')
            elif 'technology' in prompt:
                tags.append('technology')
            elif 'healthcare' in prompt:
                tags.append('healthcare')
            elif 'security' in prompt:
                tags.append('security')
        
        # Extract visual characteristics
        for match in visual_matches:
            prompt = match['prompt'].lower()
            if 'circular' in prompt:
                tags.append('circle')
            elif 'square' in prompt:
                tags.append('square')
            elif 'triangular' in prompt:
                tags.append('triangle')
            elif 'shield' in prompt:
                tags.append('shield')
            elif 'flat' in prompt:
                tags.append('flat_design')
            elif '3d' in prompt:
                tags.append('3d')
            elif 'minimalist' in prompt:
                tags.append('minimal')
            elif 'outline' in prompt:
                tags.append('outline')
            elif 'filled' in prompt:
                tags.append('filled')
            elif 'colorful' in prompt:
                tags.append('colorful')
            elif 'monochrome' in prompt:
                tags.append('monochrome')
        
        # Extract objects
        for match in object_matches:
            prompt = match['prompt'].lower()
            if 'dollar sign' in prompt:
                tags.append('dollar')
            elif 'heart' in prompt:
                tags.append('heart')
            elif 'star' in prompt:
                tags.append('star')
            elif 'lock' in prompt:
                tags.append('lock')
            elif 'key' in prompt:
                tags.append('key')
            elif 'building' in prompt:
                tags.append('building')
            elif 'car' in prompt:
                tags.append('car')
            elif 'phone' in prompt:
                tags.append('phone')
            elif 'computer' in prompt:
                tags.append('computer')
            elif 'book' in prompt:
                tags.append('book')
            elif 'clock' in prompt:
                tags.append('clock')
            elif 'chart' in prompt:
                tags.append('chart')
            elif 'arrow' in prompt:
                tags.append('arrow')
            elif 'checkmark' in prompt:
                tags.append('checkmark')
            elif 'warning' in prompt:
                tags.append('warning')
        
        return list(set(tags))  # Remove duplicates
    
    def _fallback_clip_analysis(self) -> Dict:
        """Fallback analysis when CLIP is not available"""
        return {
            'clip_analysis': {
                'business_matches': [],
                'visual_matches': [],
                'object_matches': [],
                'top_overall_matches': []
            },
            'semantic_tags': [],
            'analysis_method': 'fallback',
            'confidence': 'low'
        }
    
    def extract_filename_tags(self, filename: str) -> List[str]:
        """Extract business tags from filename"""
        business_tags = []
        
        clean_name = re.sub(r'[._-]', ' ', filename.lower())
        clean_name = re.sub(r'\.png$', '', clean_name)
        words = clean_name.split()
        
        for word in words:
            for category, terms in self.business_terms.items():
                if word in terms or any(term in word for term in terms):
                    business_tags.append(category)
                    break
        
        return list(set(business_tags))
    
    def generate_clip_enhanced_caption(self, filename: str, business_tags: List[str], 
                                     clip_analysis: Dict) -> str:
        """Generate enhanced caption using CLIP analysis"""
        clean_name = re.sub(r'[._-]', ' ', filename.lower())
        clean_name = re.sub(r'\.png$', '', clean_name)
        
        caption_parts = []
        
        if business_tags:
            caption_parts.append(f"{business_tags[0].title()} icon")
        
        # Add CLIP-detected features
        semantic_tags = clip_analysis.get('semantic_tags', [])
        if semantic_tags:
            # Get top 3 most relevant tags
            top_tags = semantic_tags[:3]
            visual_desc = ', '.join(top_tags)
            caption_parts.append(f"with {visual_desc}")
        
        caption_parts.append(f"- {clean_name.replace('_', ' ').title()}")
        
        return ' '.join(caption_parts)
    
    def process_icon(self, icon_path: Path) -> Dict:
        """Process a single icon with CLIP-enhanced analysis"""
        try:
            # Get file stats
            stat = icon_path.stat()
            
            # Calculate file hash
            with open(icon_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            
            # Extract filename and generate business tags
            filename = icon_path.name
            business_tags = self.extract_filename_tags(filename)
            
            # Analyze image content using CLIP
            clip_analysis = self.analyze_image_with_clip(str(icon_path))
            
            # Generate enhanced caption
            caption = self.generate_clip_enhanced_caption(filename, business_tags, clip_analysis)
            
            # Combine all tags
            all_tags = business_tags.copy()
            
            # Add CLIP semantic tags
            semantic_tags = clip_analysis.get('semantic_tags', [])
            all_tags.extend(semantic_tags)
            
            # Remove duplicates
            all_tags = list(set(all_tags))
            
            return {
                'id': file_hash,
                'filename': filename,
                'path': str(icon_path),
                'caption': caption,
                'tags': all_tags,
                'business_tags': business_tags,
                'semantic_tags': semantic_tags,
                'clip_analysis': clip_analysis,
                'dimensions': {'width': 64, 'height': 64},  # Placeholder
                'format': 'PNG',
                'mode': 'RGBA',
                'file_size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat(),
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                'hash': file_hash
            }
                
        except Exception as e:
            print(f"Error processing {icon_path}: {e}")
            return None
    
    def process_all_icons(self) -> List[Dict]:
        """Process all PNG icons with CLIP-enhanced analysis"""
        if not self.icons_dir.exists():
            print(f"Icons directory {self.icons_dir} not found.")
            return []
        
        png_files = list(self.icons_dir.glob("*.png"))
        if not png_files:
            print(f"No PNG files found in {self.icons_dir}")
            return []
        
        print(f"Found {len(png_files)} PNG icons to process...")
        
        if self.clip_available:
            print("CLIP-enhanced analysis enabled: Advanced semantic understanding")
        else:
            print("CLIP not available: Using fallback analysis")
        
        processed_icons = []
        for i, icon_path in enumerate(png_files, 1):
            if i % 50 == 0:
                print(f"Processing {i}/{len(png_files)} icons with CLIP...")
            
            result = self.process_icon(icon_path)
            if result:
                processed_icons.append(result)
        
        print(f"Successfully processed {len(processed_icons)} icons with CLIP")
        return processed_icons
    
    def save_metadata(self, icons: List[Dict], filename: str = "clip_enhanced_metadata.json") -> str:
        """Save CLIP-enhanced metadata to JSON file"""
        output_path = self.output_dir / filename
        
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'total_icons': len(icons),
            'clip_enabled': self.clip_available,
            'model_used': 'ViT-B/32' if self.clip_available else 'none',
            'device_used': self.device,
            'enhanced_features': [
                'CLIP semantic understanding',
                'Business concept recognition',
                'Visual style analysis',
                'Object detection',
                'Natural language descriptions'
            ],
            'icons': icons
        }
        
        with open(output_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"CLIP-enhanced metadata saved to {output_path}")
        return str(output_path)
    
    def run_clip_enhanced_ingestion(self) -> str:
        """Complete CLIP-enhanced ingestion pipeline"""
        print("Starting CLIP-Enhanced Icon Ingestion Pipeline...")
        print("Features: Business categorization + CLIP semantic understanding")
        
        # Process all icons
        icons = self.process_all_icons()
        if not icons:
            return None
        
        # Save enhanced metadata
        metadata_path = self.save_metadata(icons)
        
        # Print summary
        print("\nCLIP-Enhanced Ingestion Complete!")
        print(f"Processed {len(icons)} icons")
        print(f"CLIP analysis: {'Enabled' if self.clip_available else 'Disabled'}")
        print(f"Enhanced metadata saved to: {metadata_path}")
        
        return metadata_path


def install_clip_dependencies():
    """Install CLIP dependencies"""
    print("Installing CLIP dependencies...")
    try:
        import subprocess
        subprocess.check_call(["pip", "install", "ftfy", "regex", "clip"])
        print("✅ CLIP dependencies installed successfully!")
    except Exception as e:
        print(f"❌ Failed to install CLIP: {e}")
        print("💡 Try: pip install ftfy regex clip")


if __name__ == "__main__":
    # Check if CLIP is available
    try:
        import clip
        print("✅ CLIP is available!")
    except ImportError:
        print("❌ CLIP not found. Installing dependencies...")
        install_clip_dependencies()
        try:
            import clip
            print("✅ CLIP installed successfully!")
        except ImportError:
            print("❌ CLIP installation failed. Using fallback mode.")
    
    # Test the CLIP-enhanced processor
    processor = CLIPEnhancedProcessor()
    metadata_path = processor.run_clip_enhanced_ingestion()
    
    if metadata_path:
        print(f"\nCLIP-enhanced system ready!")
        print(f"Now understands images semantically!")
    else:
        print("\nNo icons found. Please add PNG files to the 'icons/' folder.") 