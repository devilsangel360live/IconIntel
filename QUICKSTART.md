# 🚀 Quick Start Guide

Get the Icon Intelligence Portal up and running in minutes!

## Prerequisites

- Python 3.8+ installed
- pip package manager

## Installation

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Create Sample Icons** (for testing):
   ```bash
   python create_sample_icons.py
   ```
   This creates 32 sample business-themed icons to test the system.

## First Run

1. **Start the Pipeline**:
   ```bash
   python main.py
   ```
   This will:
   - Process all PNG icons in the `icons/` folder
   - Generate metadata and thumbnails
   - Create vector embeddings for semantic search
   - Save everything to the `data/` folder

2. **Test the System**:
   ```bash
   python test_system.py
   ```
   This runs comprehensive tests to verify everything works.

## What You'll Get

After running the pipeline, you'll have:

- **`data/icon_metadata.json`** - Complete icon metadata with tags
- **`data/thumbnails/`** - 64x64 thumbnail images for fast UI loading
- **`data/icon_embeddings.pkl`** - AI embeddings for semantic search

## Project Structure

```
IconIntel/
├── icons/                 # Add your PNG icons here
├── data/                  # Generated metadata and thumbnails
├── main.py               # Main application
├── icon_processor.py     # Icon processing engine
├── vectorizer.py         # AI embedding generator
├── create_sample_icons.py # Create test icons
└── test_system.py        # System tests
```

## Adding Your Own Icons

1. Place PNG files in the `icons/` folder
2. Run `python main.py` again
3. The system will automatically:
   - Extract metadata (dimensions, file size, etc.)
   - Generate business-relevant tags from filenames
   - Create thumbnails
   - Generate AI embeddings

## Next Steps

Once Phase 1 is complete, you can:

1. **Phase 2**: Build the database and API backend
2. **Phase 3**: Create the modern web UI
3. **Phase 4**: Add search functionality
4. **Phase 5**: Implement semantic search

## Troubleshooting

- **No icons found**: Make sure you have PNG files in the `icons/` folder
- **Import errors**: Ensure all dependencies are installed with `pip install -r requirements.txt`
- **Memory issues**: The AI model loads on first use - this is normal

## Support

Check the main `README.md` for detailed documentation and architecture information. 