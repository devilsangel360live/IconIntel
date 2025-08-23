"""
Database Layer - Phase 2
SQLite database with SQLAlchemy ORM for icon storage and search
"""

import sqlite3
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime
import sqlalchemy as sa
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.sqlite import JSON


Base = declarative_base()


class Icon(Base):
    """Icon table for storing icon metadata and CLIP analysis"""
    __tablename__ = 'icons'
    
    id = Column(String(32), primary_key=True)  # MD5 hash
    filename = Column(String(255), nullable=False)
    path = Column(String(500), nullable=False)
    caption = Column(Text, nullable=False)
    business_tags = Column(JSON, nullable=False)  # List of business tags
    semantic_tags = Column(JSON, nullable=False)  # List of CLIP semantic tags
    all_tags = Column(JSON, nullable=False)  # Combined tags
    clip_analysis = Column(JSON, nullable=False)  # Full CLIP analysis
    dimensions = Column(JSON, nullable=False)  # Width/height
    file_size = Column(Integer, nullable=False)
    format = Column(String(10), default='PNG')
    created = Column(DateTime, nullable=False)
    modified = Column(DateTime, nullable=False)
    
    # Search optimization fields
    business_category = Column(String(50), nullable=True)  # Primary business category
    primary_shape = Column(String(50), nullable=True)  # Main detected shape
    primary_color = Column(String(50), nullable=True)  # Main detected color
    complexity_level = Column(String(20), default='medium')  # Simple/medium/complex
    security_score = Column(Float, default=0.0)  # Security-related confidence
    business_score = Column(Float, default=0.0)  # Business-related confidence


class IconDatabase:
    """Database manager for icon storage and retrieval"""
    
    def __init__(self, db_path: str = "database/icon_intelligence.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True)
        
        # Create SQLite engine
        self.engine = create_engine(f"sqlite:///{self.db_path}")
        
        # Create tables
        Base.metadata.create_all(self.engine)
        
        # Create session factory
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.SessionLocal = SessionLocal
        
        print(f"✅ Database initialized: {self.db_path}")
    
    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()
    
    def import_from_clip_metadata(self, metadata_path: str = "data/clip_enhanced_metadata.json") -> int:
        """Import icons from CLIP-enhanced metadata JSON"""
        if not Path(metadata_path).exists():
            print(f"❌ Metadata file not found: {metadata_path}")
            return 0
        
        print(f"🔄 Importing icons from {metadata_path}...")
        
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
        
        icons = metadata.get('icons', [])
        if not icons:
            print("❌ No icons found in metadata")
            return 0
        
        session = self.get_session()
        imported_count = 0
        
        try:
            for icon_data in icons:
                # Extract key fields for search optimization
                business_category = icon_data.get('business_tags', [None])[0] if icon_data.get('business_tags') else None
                
                # Extract primary shape and color from CLIP analysis
                clip_data = icon_data.get('clip_analysis', {})
                semantic_tags = clip_data.get('semantic_tags', [])
                
                primary_shape = None
                primary_color = None
                for tag in semantic_tags:
                    if tag in ['circle', 'square', 'triangle', 'shield', 'oval', 'diamond']:
                        primary_shape = tag
                        break
                
                for tag in semantic_tags:
                    if tag in ['red', 'blue', 'green', 'yellow', 'orange', 'purple', 'black', 'white']:
                        primary_color = tag
                        break
                
                # Calculate complexity level
                complexity_level = 'simple'
                if len(semantic_tags) > 5:
                    complexity_level = 'complex'
                elif len(semantic_tags) > 2:
                    complexity_level = 'medium'
                
                # Calculate security and business scores
                security_score = 0.0
                business_score = 0.0
                
                clip_analysis = clip_data.get('clip_analysis', {})
                for match in clip_analysis.get('business_matches', []):
                    if 'security' in match.get('prompt', '').lower():
                        security_score = max(security_score, match.get('score', 0) / 100)
                    if any(word in match.get('prompt', '').lower() for word in ['business', 'professional', 'corporate']):
                        business_score = max(business_score, match.get('score', 0) / 100)
                
                # Create icon record
                icon = Icon(
                    id=icon_data['id'],
                    filename=icon_data['filename'],
                    path=icon_data['path'],
                    caption=icon_data['caption'],
                    business_tags=icon_data['business_tags'],
                    semantic_tags=icon_data['semantic_tags'],
                    all_tags=icon_data['tags'],
                    clip_analysis=icon_data['clip_analysis'],
                    dimensions=icon_data.get('dimensions', {'width': 64, 'height': 64}),
                    file_size=icon_data['file_size'],
                    format=icon_data.get('format', 'PNG'),
                    created=datetime.fromisoformat(icon_data['created']),
                    modified=datetime.fromisoformat(icon_data['modified']),
                    business_category=business_category,
                    primary_shape=primary_shape,
                    primary_color=primary_color,
                    complexity_level=complexity_level,
                    security_score=security_score,
                    business_score=business_score
                )
                
                session.add(icon)
                imported_count += 1
                
                if imported_count % 100 == 0:
                    print(f"  Imported {imported_count}/{len(icons)} icons...")
            
            # Commit all changes
            session.commit()
            print(f"✅ Successfully imported {imported_count} icons to database")
            
        except Exception as e:
            session.rollback()
            print(f"❌ Import failed: {e}")
            return 0
        finally:
            session.close()
        
        return imported_count
    
    def search_icons(self, query: str, limit: int = 50) -> List[Dict]:
        """Search icons by query"""
        session = self.get_session()
        
        try:
            # Simple text search across tags and caption
            search_term = f"%{query.lower()}%"
            
            results = session.query(Icon).filter(
                sa.or_(
                    sa.func.lower(Icon.caption).like(search_term),
                    sa.func.lower(Icon.all_tags.cast(String)).like(search_term),
                    sa.func.lower(Icon.business_tags.cast(String)).like(search_term),
                    sa.func.lower(Icon.semantic_tags.cast(String)).like(search_term)
                )
            ).limit(limit).all()
            
            # Convert to dictionaries
            icons = []
            for icon in results:
                icon_dict = {
                    'id': icon.id,
                    'filename': icon.filename,
                    'path': icon.path,
                    'caption': icon.caption,
                    'business_tags': icon.business_tags,
                    'semantic_tags': icon.semantic_tags,
                    'all_tags': icon.all_tags,
                    'dimensions': icon.dimensions,
                    'file_size': icon.file_size,
                    'business_category': icon.business_category,
                    'primary_shape': icon.primary_shape,
                    'primary_color': icon.primary_color,
                    'complexity_level': icon.complexity_level
                }
                icons.append(icon_dict)
            
            return icons
            
        except Exception as e:
            print(f"❌ Search failed: {e}")
            return []
        finally:
            session.close()
    
    def get_icons_by_category(self, category: str, limit: int = 50) -> List[Dict]:
        """Get icons by business category"""
        session = self.get_session()
        
        try:
            results = session.query(Icon).filter(
                Icon.business_category == category
            ).limit(limit).all()
            
            icons = []
            for icon in results:
                icon_dict = {
                    'id': icon.id,
                    'filename': icon.filename,
                    'path': icon.path,
                    'caption': icon.caption,
                    'business_tags': icon.business_tags,
                    'semantic_tags': icon.semantic_tags,
                    'all_tags': icon.all_tags,
                    'dimensions': icon.dimensions,
                    'complexity_level': icon.complexity_level,
                    'business_category': icon.business_category,
                    'primary_shape': icon.primary_shape
                }
                icons.append(icon_dict)
            
            return icons
            
        except Exception as e:
            print(f"❌ Category search failed: {e}")
            return []
        finally:
            session.close()
    
    def get_icons_by_shape(self, shape: str, limit: int = 50) -> List[Dict]:
        """Get icons by primary shape"""
        session = self.get_session()
        
        try:
            results = session.query(Icon).filter(
                Icon.primary_shape == shape
            ).limit(limit).all()
            
            icons = []
            for icon in results:
                icon_dict = {
                    'id': icon.id,
                    'filename': icon.filename,
                    'path': icon.path,
                    'caption': icon.caption,
                    'business_tags': icon.business_tags,
                    'semantic_tags': icon.semantic_tags,
                    'all_tags': icon.all_tags,
                    'dimensions': icon.dimensions,
                    'complexity_level': icon.complexity_level,
                    'business_category': icon.business_category,
                    'primary_shape': icon.primary_shape
                }
                icons.append(icon_dict)
            
            return icons
            
        except Exception as e:
            print(f"❌ Shape search failed: {e}")
            return []
        finally:
            session.close()
    
    def get_icons_by_complexity(self, complexity: str, limit: int = 50) -> List[Dict]:
        """Get icons by complexity level - Updated to include all_tags field"""
        session = self.get_session()
        
        try:
            results = session.query(Icon).filter(
                Icon.complexity_level == complexity
            ).limit(limit).all()
            
            icons = []
            for icon in results:
                icon_dict = {
                    'id': icon.id,
                    'filename': icon.filename,
                    'path': icon.path,
                    'caption': icon.caption,
                    'business_tags': icon.business_tags,
                    'semantic_tags': icon.semantic_tags,
                    'all_tags': icon.all_tags,
                    'dimensions': icon.dimensions,
                    'complexity_level': icon.complexity_level,
                    'business_category': icon.business_category,
                    'primary_shape': icon.primary_shape
                }
                icons.append(icon_dict)
            
            return icons
            
        except Exception as e:
            print(f"❌ Complexity search failed: {e}")
            return []
        finally:
            session.close()
    
    def get_database_stats(self) -> Dict:
        """Get database statistics"""
        session = self.get_session()
        
        try:
            total_icons = session.query(Icon).count()
            
            # Count by business category
            categories = session.query(Icon.business_category, sa.func.count(Icon.id)).group_by(Icon.business_category).all()
            category_counts = {cat: count for cat, count in categories if cat}
            
            # Count by shape
            shapes = session.query(Icon.primary_shape, sa.func.count(Icon.id)).group_by(Icon.primary_shape).all()
            shape_counts = {shape: count for shape, count in shapes if shape}
            
            # Count by complexity
            complexities = session.query(Icon.complexity_level, sa.func.count(Icon.id)).group_by(Icon.complexity_level).all()
            complexity_counts = {comp: count for comp, count in complexities}
            
            return {
                'total_icons': total_icons,
                'category_counts': category_counts,
                'shape_counts': shape_counts,
                'complexity_counts': complexity_counts
            }
            
        except Exception as e:
            print(f"❌ Stats failed: {e}")
            return {}
        finally:
            session.close()


if __name__ == "__main__":
    # Test database functionality
    db = IconDatabase()
    
    # Import icons from CLIP metadata
    imported = db.import_from_clip_metadata()
    
    if imported > 0:
        # Show database stats
        stats = db.get_database_stats()
        print(f"\n📊 Database Statistics:")
        print(f"  Total Icons: {stats.get('total_icons', 0)}")
        print(f"  Categories: {stats.get('category_counts', {})}")
        print(f"  Shapes: {stats.get('shape_counts', {})}")
        print(f"  Complexity: {stats.get('complexity_counts', {})}")
        
        # Test search
        print(f"\n🔍 Testing search for 'security':")
        results = db.search_icons('security', limit=5)
        for icon in results:
            print(f"  • {icon['filename']} - {icon['caption']}")
    else:
        print("❌ No icons imported. Check metadata file.") 