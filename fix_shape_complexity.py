"""
Fix Shape and Complexity Detection
This script updates the database to properly populate Primary Shape and Complexity Level fields
"""

import json
from pathlib import Path
from datetime import datetime
from database import IconDatabase, Icon
import re

def extract_shape_from_tags(tags, filename):
    """Extract primary shape from tags and filename"""
    
    # Common shape keywords
    shape_keywords = {
        'circle': ['circle', 'circular', 'round', 'globe', 'dot', 'ball'],
        'square': ['square', 'box', 'rectangle', 'rectangular', 'grid', 'tile'],
        'triangle': ['triangle', 'arrow_up', 'arrow_down', 'pointer', 'delta'],
        'shield': ['shield', 'protection', 'security', 'safe', 'guard'],
        'star': ['star', 'rating', 'favorite', 'bookmark'],
        'diamond': ['diamond', 'gem', 'crystal'],
        'heart': ['heart', 'love', 'like'],
        'hexagon': ['hexagon', 'hex'],
        'octagon': ['octagon', 'stop'],
        'oval': ['oval', 'ellipse']
    }
    
    # Check tags for shape keywords
    all_text = ' '.join(tags + [filename.lower()])
    
    for shape, keywords in shape_keywords.items():
        for keyword in keywords:
            if keyword in all_text:
                return shape
    
    # Default shape detection based on common patterns
    if any(word in all_text for word in ['arrow', 'direction', 'pointer']):
        return 'triangle'
    elif any(word in all_text for word in ['button', 'interface', 'ui']):
        return 'square'
    elif any(word in all_text for word in ['icon', 'symbol']):
        return 'circle'
    
    return 'circle'  # Default shape

def extract_complexity_from_tags(tags, filename, clip_scores):
    """Extract complexity level from tags, filename, and CLIP analysis"""
    
    # Simple complexity indicators
    simple_indicators = [
        'simple', 'basic', 'minimal', 'clean', 'single', 'dot', 'line',
        'arrow', 'plus', 'minus', 'cross', 'check', 'x'
    ]
    
    # Complex complexity indicators
    complex_indicators = [
        'detailed', 'complex', 'chart', 'graph', 'data_visualization',
        'multiple', 'advanced', 'analytics', 'dashboard', 'report',
        'biometric', 'machine_learning', 'artificial_intelligence'
    ]
    
    all_text = ' '.join(tags + [filename.lower()])
    
    # Check for complexity indicators
    simple_count = sum(1 for indicator in simple_indicators if indicator in all_text)
    complex_count = sum(1 for indicator in complex_indicators if indicator in all_text)
    
    # Consider number of high-confidence tags as complexity indicator
    high_confidence_count = len(clip_scores) if clip_scores else 0
    tag_count = len(tags)
    
    # More balanced complexity detection
    if complex_count > 1 or (complex_count > 0 and high_confidence_count > 10):
        return 'complex'
    elif simple_count > 1 or (simple_count > 0 and high_confidence_count < 5 and tag_count < 6):
        return 'simple'
    else:
        return 'medium'

def fix_shape_and_complexity():
    """Fix the shape and complexity fields in the database"""
    
    print("Fixing Primary Shape and Complexity Level fields...")
    
    # Initialize database
    db = IconDatabase()
    session = db.get_session()
    
    try:
        # Get all icons from database
        icons = session.query(Icon).all()
        print(f"Found {len(icons)} icons to update...")
        
        updated_count = 0
        shape_stats = {}
        complexity_stats = {}
        
        for icon in icons:
            # Extract data from CLIP analysis
            clip_analysis = icon.clip_analysis or {}
            clip_scores = clip_analysis.get('clip_scores', {})
            
            # Get tags
            all_tags = icon.all_tags or []
            business_tags = icon.business_tags or []
            tags = list(set(all_tags + business_tags))
            
            # Extract shape and complexity
            primary_shape = extract_shape_from_tags(tags, icon.filename)
            complexity_level = extract_complexity_from_tags(tags, icon.filename, clip_scores)
            
            # Update the icon
            icon.primary_shape = primary_shape
            icon.complexity_level = complexity_level
            
            # Update stats
            shape_stats[primary_shape] = shape_stats.get(primary_shape, 0) + 1
            complexity_stats[complexity_level] = complexity_stats.get(complexity_level, 0) + 1
            
            updated_count += 1
            
            if updated_count % 100 == 0:
                print(f"Updated {updated_count} icons...")
        
        # Commit changes
        session.commit()
        
        print(f"\nSuccessfully updated {updated_count} icons!")
        print(f"\nShape Distribution:")
        for shape, count in sorted(shape_stats.items()):
            print(f"  {shape}: {count} icons")
        
        print(f"\nComplexity Distribution:")
        for complexity, count in sorted(complexity_stats.items()):
            print(f"  {complexity}: {count} icons")
        
        print("\nYour Icon Intelligence Portal now has proper shape and complexity filters!")
        
    except Exception as e:
        print(f"Error updating database: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    fix_shape_and_complexity()
