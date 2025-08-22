"""
Configuration - Centralized settings for the Icon Intelligence Portal
"""

import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent
ICONS_DIR = PROJECT_ROOT / "icons"
DATA_DIR = PROJECT_ROOT / "data"
THUMBNAILS_DIR = DATA_DIR / "thumbnails"
DATABASE_DIR = PROJECT_ROOT / "database"

# Ensure directories exist
ICONS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
THUMBNAILS_DIR.mkdir(exist_ok=True)
DATABASE_DIR.mkdir(exist_ok=True)

# Icon processing settings
THUMBNAIL_SIZE = (64, 64)
SUPPORTED_FORMATS = ['.png', '.PNG']
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB

# AI/Vectorization settings
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
SIMILARITY_THRESHOLD = 0.1

# Business vocabulary for tag generation
BUSINESS_TERMS = {
    'growth': ['growth', 'increase', 'up', 'rise', 'climb', 'boost', 'expand'],
    'trend': ['trend', 'chart', 'graph', 'line', 'curve', 'data', 'analytics'],
    'arrow': ['arrow', 'direction', 'point', 'guide', 'navigate', 'flow'],
    'business': ['business', 'corporate', 'office', 'work', 'professional', 'enterprise'],
    'technology': ['tech', 'digital', 'computer', 'software', 'app', 'innovation', 'ai'],
    'finance': ['money', 'finance', 'dollar', 'currency', 'bank', 'investment', 'profit'],
    'people': ['person', 'team', 'group', 'user', 'customer', 'employee', 'leadership'],
    'process': ['process', 'flow', 'workflow', 'pipeline', 'procedure', 'methodology'],
    'success': ['success', 'check', 'done', 'complete', 'achievement', 'victory', 'win'],
    'security': ['security', 'lock', 'shield', 'protect', 'safe', 'secure', 'privacy'],
    'communication': ['communication', 'message', 'email', 'chat', 'talk', 'connect'],
    'collaboration': ['collaboration', 'teamwork', 'partnership', 'cooperation', 'unite'],
    'innovation': ['innovation', 'creative', 'idea', 'invention', 'breakthrough', 'new'],
    'quality': ['quality', 'excellence', 'premium', 'best', 'superior', 'outstanding'],
    'efficiency': ['efficiency', 'speed', 'fast', 'quick', 'optimize', 'streamline'],
    'strategy': ['strategy', 'plan', 'roadmap', 'vision', 'goal', 'objective', 'target']
}

# UI settings
GRID_COLUMNS = 6
ITEMS_PER_PAGE = 24
HOVER_DELAY = 300  # milliseconds

# Search settings
MAX_SEARCH_RESULTS = 100
FUZZY_SEARCH_ENABLED = True
EXACT_MATCH_WEIGHT = 0.7
SEMANTIC_MATCH_WEIGHT = 0.3

# Performance settings
BATCH_SIZE = 10  # Process icons in batches
CACHE_ENABLED = True
CACHE_TTL = 3600  # 1 hour

# Development settings
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO') 