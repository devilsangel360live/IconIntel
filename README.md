# Icon Intelligence Portal

An intelligent icon management and discovery platform that uses AI-powered tagging and semantic search to help users find and organize business icons efficiently.

## Features

- **AI-Powered Icon Tagging**: Automatic icon analysis using CLIP and computer vision
- **Intelligent Search**: Semantic search across icon metadata and visual content
- **Advanced Filtering**: Multi-dimensional filtering with AND logic (category, shape, complexity)
- **Dynamic Counts**: Real-time filter counts showing intersection results
- **Web Interface**: Modern, responsive web UI for browsing and searching icons
- **RESTful API**: Full-featured API for integration with other systems

## Prerequisites

- Python 3.8+
- NVIDIA GPU with CUDA support (recommended for AI processing)
- 8GB+ RAM
- SQLite3

## Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/icon-intelligence-portal.git
cd icon-intelligence-portal
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Prepare Your Icons

Place your icon files in the `icons/` directory. Supported formats:
- PNG (recommended)
- JPG/JPEG
- SVG
- ICO

### 4. Set Up the Database

```bash
python database.py
```

### 5. Import and Tag Icons

```bash
python import_enhanced_metadata.py
```

### 6. Start the Web Interface

```bash
python api.py
```

The portal will be available at: http://localhost:8000

## Project Structure

```
IconIntel/
├── api.py                          # FastAPI backend server
├── database.py                     # Database models and operations
├── enhanced_icon_tagger.py         # Core AI tagging system
├── import_enhanced_metadata.py     # Icon import script
├── fix_shape_complexity.py         # Shape and complexity detection
├── custom_vocabulary_updater.py    # Custom vocabulary management
├── add_custom_vocabulary.py        # Vocabulary addition interface
├── ui/                             # Web interface files
│   ├── index.html                  # Main HTML page
│   ├── styles.css                  # CSS styling
│   └── script.js                   # Frontend JavaScript
├── icons/                          # Icon storage directory
├── database/                       # SQLite database files
├── data/                           # Metadata and configuration files
└── requirements.txt                # Python dependencies
```

## Configuration

### Environment Variables

Create a `.env` file in the root directory:

```env
# Database
DATABASE_PATH=database/icon_intelligence.db

# API Settings
API_HOST=0.0.0.0
API_PORT=8000

# AI Model Settings
DEVICE=cuda  # or cpu
MODEL_CACHE_DIR=./models
```

### Custom Vocabulary

To add custom tags and categories:

1. Run the vocabulary updater:
```bash
python add_custom_vocabulary.py
```

2. Follow the interactive prompts to add:
   - Business categories
   - Shape classifications
   - Complexity levels
   - Custom tags and synonyms

## Usage

### Web Interface

1. **Browse Icons**: Use the main grid to browse all available icons
2. **Search**: Use the search bar for text-based queries
3. **Filter**: Apply multiple filters using the sidebar checkboxes
4. **View Details**: Click on any icon to see detailed metadata and tags

### API Endpoints

- `GET /` - Web interface
- `GET /browse` - Browse icons with filters and pagination
- `GET /search` - Search icons by query
- `GET /stats` - Database statistics
- `GET /categories` - Available business categories
- `GET /shapes` - Available shape classifications
- `GET /health` - Health check

### Filter Examples

- **Single Filter**: `GET /browse?category=security`
- **Multiple Categories**: `GET /browse?category=security,healthcare`
- **Complex Filtering**: `GET /browse?category=security&complexity=complex&shape=shield`

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Code Style

This project follows PEP 8 guidelines. Use a linter like `flake8`:

```bash
pip install flake8
flake8 .
```

### Database Migrations

When modifying the database schema:

1. Update the models in `database.py`
2. Run the migration script:
```bash
python -m database.migrate
```

## Troubleshooting

### Common Issues

1. **CUDA Not Available**
   - Install PyTorch with CUDA support
   - Check GPU drivers and CUDA installation

2. **Database Connection Errors**
   - Verify SQLite3 is installed
   - Check file permissions for database directory

3. **AI Model Loading Issues**
   - Ensure sufficient RAM (8GB+)
   - Check model cache directory permissions

### Performance Optimization

- Use GPU acceleration for AI processing
- Optimize icon sizes (recommended: 64x64 to 256x256)
- Enable database indexing for large icon collections

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the documentation in `/docs`
- Review the troubleshooting section above

## Acknowledgments

- CLIP model by OpenAI
- FastAPI framework
- SQLAlchemy ORM
- Modern web technologies (HTML5, CSS3, ES6+)
