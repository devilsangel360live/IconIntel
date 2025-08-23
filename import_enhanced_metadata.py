"""
Import Enhanced Custom Metadata into Database
This script imports your enhanced icon metadata with custom vocabulary into the database
"""

import json
from pathlib import Path
from datetime import datetime
from database import IconDatabase

def import_enhanced_metadata():
    """Import the enhanced custom metadata into the database"""
    
    # Path to your enhanced metadata
    metadata_path = "data/enhanced_icon_metadata_custom_20250822_195735.json"
    
    if not Path(metadata_path).exists():
        print(f"Error: Metadata file not found: {metadata_path}")
        return
    
    print("Importing enhanced custom metadata into database...")
    
    # Initialize database
    db = IconDatabase()
    
    # Load the metadata
    with open(metadata_path, 'r') as f:
        metadata = json.load(f)
    
    icons = metadata.get('icons', [])
    if not icons:
        print("No icons found in metadata")
        return
    
    print(f"Found {len(icons)} icons to import...")
    
    # Import each icon with proper field mapping
    imported_count = 0
    session = db.get_session()
    
    try:
        for icon_data in icons:
            # Map the fields to what the database expects
            db_icon = {
                'id': icon_data.get('id'),
                'filename': icon_data.get('filename'),
                'path': icon_data.get('path'),
                'caption': icon_data.get('caption'),
                'business_tags': icon_data.get('tags', []),  # Map 'tags' to 'business_tags'
                'semantic_tags': icon_data.get('high_confidence_tags', []),
                'all_tags': icon_data.get('tags', []),
                'clip_analysis': {
                    'clip_scores': icon_data.get('clip_scores', {}),
                    'high_confidence_tags': icon_data.get('high_confidence_tags', []),
                    'filename_hints': icon_data.get('filename_hints', []),
                    'color_tags': icon_data.get('color_tags', []),
                    'category_tags': icon_data.get('category_tags', [])
                },
                'dimensions': icon_data.get('dimensions', {}),
                'file_size': 0,  # Default value
                'format': 'PNG',
                'created': datetime.now(),
                'modified': datetime.now(),
                'business_category': icon_data.get('category_tags', [None])[0] if icon_data.get('category_tags') else None,
                'primary_shape': None,  # Will be extracted from tags
                'primary_color': icon_data.get('color_tags', [None])[0] if icon_data.get('color_tags') else None,
                'complexity_level': 'medium',  # Default value
                'security_score': 0.0,  # Default value
                'business_score': 0.0  # Default value
            }
            
            # Try to import this icon
            try:
                # Use the database's import method if available, otherwise insert directly
                if hasattr(db, 'insert_icon'):
                    db.insert_icon(db_icon)
                else:
                    # Direct database insertion
                    from database import Icon
                    icon_obj = Icon(**db_icon)
                    session.add(icon_obj)
                
                imported_count += 1
                
                if imported_count % 100 == 0:
                    print(f"Imported {imported_count} icons...")
                    
            except Exception as e:
                print(f"Error importing {icon_data.get('filename', 'unknown')}: {e}")
                continue
        
        # Commit all changes
        session.commit()
        print(f"Successfully imported {imported_count} icons into database!")
        
        # Show database stats
        try:
            stats = db.get_database_stats()
            print(f"Database now contains {stats['total_icons']} icons")
            print(f"Categories: {list(stats['category_counts'].keys())}")
        except:
            print("Could not retrieve database stats")
        
        print("\nYour Icon Intelligence Portal is now ready!")
        print("Open http://localhost:8000 in your browser to start using the UI")
        
    except Exception as e:
        print(f"Import failed: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    import_enhanced_metadata()
