"""
Computer Vision Icon Processor - Analyzes actual image content
Uses computer vision to detect shapes, objects, colors, and patterns
"""

import os
import hashlib
import json
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import re
from datetime import datetime
import numpy as np

# Try to import computer vision libraries
try:
    import cv2
    CV_AVAILABLE = True
except ImportError:
    CV_AVAILABLE = False
    print("OpenCV not available. Install with: pip install opencv-python")

try:
    from PIL import Image, ImageDraw, ImageFilter
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("Pillow not available. Install with: pip install pillow")

try:
    from sklearn.cluster import KMeans
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Scikit-learn not available. Install with: pip install scikit-learn")


class ComputerVisionProcessor:
    """Processes icons using computer vision to detect visual features"""
    
    def __init__(self, icons_dir: str = "icons", output_dir: str = "data"):
        self.icons_dir = Path(icons_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # Check available libraries
        self.cv_available = CV_AVAILABLE
        self.pil_available = PIL_AVAILABLE
        self.sklearn_available = SKLEARN_AVAILABLE
        
        if not self.cv_available and not self.pil_available:
            print("Warning: No image processing libraries available")
            print("Install with: pip install opencv-python pillow scikit-learn")
        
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
    
    def analyze_image_content(self, image_path: str) -> Dict:
        """Analyze image content using computer vision"""
        if not self.cv_available and not self.pil_available:
            return self._fallback_analysis()
        
        try:
            if self.cv_available:
                return self._opencv_analysis(image_path)
            elif self.pil_available:
                return self._pillow_analysis(image_path)
        except Exception as e:
            print(f"Computer vision analysis failed: {e}")
            return self._fallback_analysis()
    
    def _opencv_analysis(self, image_path: str) -> Dict:
        """Analyze image using OpenCV"""
        # Read image
        img = cv2.imread(image_path)
        if img is None:
            return self._fallback_analysis()
        
        # Convert to different color spaces
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Get image dimensions
        height, width = img.shape[:2]
        
        # Analyze shapes and contours
        shapes = self._detect_shapes_opencv(gray)
        
        # Analyze colors
        colors = self._analyze_colors_opencv(img, hsv)
        
        # Analyze patterns and textures
        patterns = self._analyze_patterns_opencv(gray)
        
        # Detect objects and symbols
        objects = self._detect_objects_opencv(gray)
        
        return {
            'dimensions': {'width': width, 'height': height},
            'shapes': shapes,
            'colors': colors,
            'patterns': patterns,
            'objects': objects,
            'analysis_method': 'opencv'
        }
    
    def _pillow_analysis(self, image_path: str) -> Dict:
        """Analyze image using Pillow"""
        try:
            img = Image.open(image_path)
            width, height = img.size
            
            # Convert to different modes
            gray = img.convert('L')
            rgb = img.convert('RGB')
            
            # Analyze shapes (basic edge detection)
            shapes = self._detect_shapes_pillow(gray)
            
            # Analyze colors
            colors = self._analyze_colors_pillow(rgb)
            
            # Analyze patterns
            patterns = self._analyze_patterns_pillow(gray)
            
            # Basic object detection
            objects = self._detect_objects_pillow(gray)
            
            return {
                'dimensions': {'width': width, 'height': height},
                'shapes': shapes,
                'colors': colors,
                'patterns': patterns,
                'objects': objects,
                'analysis_method': 'pillow'
            }
        except Exception as e:
            print(f"Pillow analysis failed: {e}")
            return self._fallback_analysis()
    
    def _detect_shapes_opencv(self, gray_img) -> List[str]:
        """Detect shapes using OpenCV"""
        shapes = []
        
        try:
            # Edge detection
            edges = cv2.Canny(gray_img, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                # Approximate contour to polygon
                epsilon = 0.02 * cv2.arcLength(contour, True)
                approx = cv2.approxPolyDP(contour, epsilon, True)
                
                # Classify shapes
                if len(approx) == 3:
                    shapes.append('triangle')
                elif len(approx) == 4:
                    # Check if it's a square or rectangle
                    x, y, w, h = cv2.boundingRect(approx)
                    aspect_ratio = float(w) / h
                    if 0.95 <= aspect_ratio <= 1.05:
                        shapes.append('square')
                    else:
                        shapes.append('rectangle')
                elif len(approx) > 8:
                    # Check if it's a circle
                    area = cv2.contourArea(contour)
                    perimeter = cv2.arcLength(contour, True)
                    if perimeter > 0:
                        circularity = 4 * np.pi * area / (perimeter * perimeter)
                        if circularity > 0.8:
                            shapes.append('circle')
                        elif circularity > 0.6:
                            shapes.append('oval')
            
            # Remove duplicates and return
            return list(set(shapes))
            
        except Exception as e:
            print(f"Shape detection failed: {e}")
            return []
    
    def _detect_shapes_pillow(self, gray_img) -> List[str]:
        """Basic shape detection using Pillow"""
        shapes = []
        
        try:
            # Convert to numpy array for analysis
            img_array = np.array(gray_img)
            
            # Simple threshold-based shape detection
            # This is a simplified approach - OpenCV is much better
            threshold = 128
            binary = img_array > threshold
            
            # Count white pixels (assuming icons are dark on light background)
            white_pixels = np.sum(binary)
            total_pixels = binary.size
            
            if white_pixels > 0:
                # Very basic shape hints based on pixel distribution
                if white_pixels / total_pixels > 0.7:
                    shapes.append('filled')
                else:
                    shapes.append('outline')
            
        except Exception as e:
            print(f"Pillow shape detection failed: {e}")
        
        return shapes
    
    def _analyze_colors_opencv(self, img, hsv_img) -> Dict:
        """Analyze colors using OpenCV"""
        colors = {}
        
        try:
            # Get dominant colors using K-means clustering
            if self.sklearn_available:
                # Reshape image for clustering
                pixels = img.reshape(-1, 3)
                
                # Use K-means to find dominant colors
                kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
                kmeans.fit(pixels)
                
                # Get color labels and counts
                labels = kmeans.labels_
                unique_labels, counts = np.unique(labels, return_counts=True)
                
                # Get the dominant colors
                dominant_colors = kmeans.cluster_centers_
                
                # Convert BGR to RGB for better color names
                for i, (label, count) in enumerate(zip(unique_labels, counts)):
                    if count > len(pixels) * 0.1:  # Only significant colors
                        b, g, r = dominant_colors[label]
                        color_name = self._classify_color(r, g, b)
                        colors[color_name] = int(count)
            
            # Analyze color distribution
            h, s, v = cv2.split(hsv_img)
            
            # Check for specific color ranges
            if np.mean(s) > 100:  # High saturation
                colors['saturated'] = True
            if np.mean(v) > 150:  # High brightness
                colors['bright'] = True
            elif np.mean(v) < 100:  # Low brightness
                colors['dark'] = True
            
        except Exception as e:
            print(f"Color analysis failed: {e}")
        
        return colors
    
    def _analyze_colors_pillow(self, rgb_img) -> Dict:
        """Analyze colors using Pillow"""
        colors = {}
        
        try:
            # Convert to numpy array
            img_array = np.array(rgb_img)
            
            # Get average RGB values
            avg_r = np.mean(img_array[:, :, 0])
            avg_g = np.mean(img_array[:, :, 1])
            avg_b = np.mean(img_array[:, :, 2])
            
            # Classify dominant color
            if avg_r > avg_g and avg_r > avg_b:
                colors['red_dominant'] = True
            elif avg_g > avg_r and avg_g > avg_b:
                colors['green_dominant'] = True
            elif avg_b > avg_r and avg_b > avg_g:
                colors['blue_dominant'] = True
            
            # Check brightness
            brightness = (avg_r + avg_g + avg_b) / 3
            if brightness > 200:
                colors['light'] = True
            elif brightness < 100:
                colors['dark'] = True
            
        except Exception as e:
            print(f"Pillow color analysis failed: {e}")
        
        return colors
    
    def _analyze_patterns_opencv(self, gray_img) -> List[str]:
        """Analyze patterns and textures using OpenCV"""
        patterns = []
        
        try:
            # Edge density analysis
            edges = cv2.Canny(gray_img, 50, 150)
            edge_density = np.sum(edges > 0) / edges.size
            
            if edge_density > 0.1:
                patterns.append('detailed')
            elif edge_density < 0.01:
                patterns.append('simple')
            
            # Texture analysis using Laplacian variance
            laplacian = cv2.Laplacian(gray_img, cv2.CV_64F)
            texture_variance = np.var(laplacian)
            
            if texture_variance > 1000:
                patterns.append('textured')
            elif texture_variance < 100:
                patterns.append('smooth')
            
            # Check for grid patterns
            # This is a simplified approach
            if edge_density > 0.05 and texture_variance > 500:
                patterns.append('patterned')
            
        except Exception as e:
            print(f"Pattern analysis failed: {e}")
        
        return patterns
    
    def _analyze_patterns_pillow(self, gray_img) -> List[str]:
        """Basic pattern analysis using Pillow"""
        patterns = []
        
        try:
            img_array = np.array(gray_img)
            
            # Simple variance-based texture detection
            variance = np.var(img_array)
            
            if variance > 1000:
                patterns.append('textured')
            elif variance < 100:
                patterns.append('smooth')
            
        except Exception as e:
            print(f"Pillow pattern analysis failed: {e}")
        
        return patterns
    
    def _detect_objects_opencv(self, gray_img) -> List[str]:
        """Detect objects and symbols using OpenCV"""
        objects = []
        
        try:
            # Template matching for common symbols
            # This is a simplified approach - real object detection would use ML models
            
            # Edge-based object detection
            edges = cv2.Canny(gray_img, 50, 150)
            
            # Find contours that might represent objects
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > 100:  # Filter out noise
                    # Basic object classification based on contour properties
                    x, y, w, h = cv2.boundingRect(contour)
                    aspect_ratio = float(w) / h
                    
                    if aspect_ratio > 2:
                        objects.append('horizontal')
                    elif aspect_ratio < 0.5:
                        objects.append('vertical')
                    else:
                        objects.append('balanced')
            
        except Exception as e:
            print(f"Object detection failed: {e}")
        
        return objects
    
    def _detect_objects_pillow(self, gray_img) -> List[str]:
        """Basic object detection using Pillow"""
        objects = []
        
        try:
            img_array = np.array(gray_img)
            
            # Simple object hints based on image characteristics
            # This is very basic - real detection would use ML models
            
            # Check if image has significant content
            if np.std(img_array) > 50:
                objects.append('content')
            else:
                objects.append('minimal')
            
        except Exception as e:
            print(f"Pillow object detection failed: {e}")
        
        return objects
    
    def _classify_color(self, r: int, g: int, b: int) -> str:
        """Classify RGB values into color names"""
        # Simple color classification
        if r > 200 and g < 100 and b < 100:
            return 'red'
        elif g > 200 and r < 100 and b < 100:
            return 'green'
        elif b > 200 and r < 100 and g < 100:
            return 'blue'
        elif r > 200 and g > 200 and b < 100:
            return 'yellow'
        elif r > 200 and b > 200 and g < 100:
            return 'magenta'
        elif g > 200 and b > 200 and r < 100:
            return 'cyan'
        elif r > 200 and g > 200 and b > 200:
            return 'white'
        elif r < 100 and g < 100 and b < 100:
            return 'black'
        else:
            return 'mixed'
    
    def _fallback_analysis(self) -> Dict:
        """Fallback analysis when computer vision is not available"""
        return {
            'dimensions': {'width': 64, 'height': 64},
            'shapes': [],
            'colors': {},
            'patterns': [],
            'objects': [],
            'analysis_method': 'fallback'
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
    
    def generate_enhanced_caption(self, filename: str, business_tags: List[str], 
                                visual_analysis: Dict) -> str:
        """Generate enhanced caption with visual analysis"""
        clean_name = re.sub(r'[._-]', ' ', filename.lower())
        clean_name = re.sub(r'\.png$', '', clean_name)
        
        caption_parts = []
        
        if business_tags:
            caption_parts.append(f"{business_tags[0].title()} icon")
        
        # Add visual features
        visual_features = []
        
        if visual_analysis.get('shapes'):
            visual_features.extend(visual_analysis['shapes'][:2])
        
        if visual_analysis.get('colors'):
            color_names = list(visual_analysis['colors'].keys())[:2]
            visual_features.extend(color_names)
        
        if visual_analysis.get('patterns'):
            visual_features.extend(visual_analysis['patterns'][:2])
        
        if visual_features:
            visual_desc = ', '.join(visual_features[:3])
            caption_parts.append(f"with {visual_desc}")
        
        caption_parts.append(f"- {clean_name.replace('_', ' ').title()}")
        
        return ' '.join(caption_parts)
    
    def process_icon(self, icon_path: Path) -> Dict:
        """Process a single icon with computer vision analysis"""
        try:
            # Get file stats
            stat = icon_path.stat()
            
            # Calculate file hash
            with open(icon_path, 'rb') as f:
                file_hash = hashlib.md5(f.read()).hexdigest()
            
            # Extract filename and generate business tags
            filename = icon_path.name
            business_tags = self.extract_filename_tags(filename)
            
            # Analyze image content using computer vision
            visual_analysis = self.analyze_image_content(str(icon_path))
            
            # Generate enhanced caption
            caption = self.generate_enhanced_caption(filename, business_tags, visual_analysis)
            
            # Combine all tags
            all_tags = business_tags.copy()
            
            # Add visual tags
            if visual_analysis.get('shapes'):
                all_tags.extend(visual_analysis['shapes'])
            if visual_analysis.get('colors'):
                all_tags.extend(list(visual_analysis['colors'].keys()))
            if visual_analysis.get('patterns'):
                all_tags.extend(visual_analysis['patterns'])
            if visual_analysis.get('objects'):
                all_tags.extend(visual_analysis['objects'])
            
            # Remove duplicates
            all_tags = list(set(all_tags))
            
            return {
                'id': file_hash,
                'filename': filename,
                'path': str(icon_path),
                'caption': caption,
                'tags': all_tags,
                'business_tags': business_tags,
                'visual_tags': [tag for tag in all_tags if tag not in business_tags],
                'visual_analysis': visual_analysis,
                'dimensions': visual_analysis.get('dimensions', {'width': 64, 'height': 64}),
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
        """Process all PNG icons with computer vision analysis"""
        if not self.icons_dir.exists():
            print(f"Icons directory {self.icons_dir} not found.")
            return []
        
        png_files = list(self.icons_dir.glob("*.png"))
        if not png_files:
            print(f"No PNG files found in {self.icons_dir}")
            return []
        
        print(f"Found {len(png_files)} PNG icons to process...")
        
        if self.cv_available:
            print("Computer vision enabled: OpenCV analysis")
        elif self.pil_available:
            print("Computer vision enabled: Pillow analysis")
        else:
            print("Computer vision disabled: Using fallback analysis")
        
        processed_icons = []
        for i, icon_path in enumerate(png_files, 1):
            if i % 50 == 0:
                print(f"Processing {i}/{len(png_files)} icons...")
            
            result = self.process_icon(icon_path)
            if result:
                processed_icons.append(result)
        
        print(f"Successfully processed {len(processed_icons)} icons")
        return processed_icons
    
    def save_metadata(self, icons: List[Dict], filename: str = "cv_enhanced_metadata.json") -> str:
        """Save computer vision enhanced metadata to JSON file"""
        output_path = self.output_dir / filename
        
        metadata = {
            'generated_at': datetime.now().isoformat(),
            'total_icons': len(icons),
            'computer_vision_enabled': self.cv_available or self.pil_available,
            'cv_libraries': {
                'opencv': self.cv_available,
                'pillow': self.pil_available,
                'scikit_learn': self.sklearn_available
            },
            'icons': icons
        }
        
        with open(output_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        print(f"Computer vision enhanced metadata saved to {output_path}")
        return str(output_path)
    
    def run_cv_enhanced_ingestion(self) -> str:
        """Complete computer vision enhanced ingestion pipeline"""
        print("Starting Computer Vision Enhanced Icon Ingestion Pipeline...")
        
        if self.cv_available:
            print("Features: Business categorization + OpenCV visual analysis")
        elif self.pil_available:
            print("Features: Business categorization + Pillow visual analysis")
        else:
            print("Features: Business categorization + Fallback analysis")
        
        # Process all icons
        icons = self.process_all_icons()
        if not icons:
            return None
        
        # Save enhanced metadata
        metadata_path = self.save_metadata(icons)
        
        # Print summary
        print("\nComputer Vision Enhanced Ingestion Complete!")
        print(f"Processed {len(icons)} icons")
        print(f"Computer vision analysis: {'Enabled' if (self.cv_available or self.pil_available) else 'Disabled'}")
        print(f"Enhanced metadata saved to: {metadata_path}")
        
        return metadata_path


if __name__ == "__main__":
    # Test the computer vision processor
    processor = ComputerVisionProcessor()
    metadata_path = processor.run_cv_enhanced_ingestion()
    
    if metadata_path:
        print(f"\nComputer vision enhanced system ready!")
        print(f"Now analyzes actual image content, not just filenames!")
    else:
        print("\nNo icons found. Please add PNG files to the 'icons/' folder.") 