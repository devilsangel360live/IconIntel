"""
Icon Intelligence Portal - Main Application
Orchestrates the complete icon processing and vectorization pipeline
"""

import os
import sys
from pathlib import Path
from icon_processor import IconProcessor
from vectorizer import vectorize_from_metadata


def print_banner():
    """Print the application banner"""
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                    🎯 Icon Intelligence Portal              ║
    ║                                                              ║
    ║              Centric Consulting - Icon Discovery            ║
    ╚══════════════════════════════════════════════════════════════╝
    """)


def check_icons_directory():
    """Check if icons directory exists and has PNG files"""
    icons_dir = Path("icons")
    
    if not icons_dir.exists():
        print("📁 Creating icons directory...")
        icons_dir.mkdir(exist_ok=True)
        print("⚠️  Icons directory created. Please add PNG files and run again.")
        return False
    
    png_files = list(icons_dir.glob("*.png"))
    if not png_files:
        print("⚠️  No PNG files found in icons/ directory.")
        print("   Please add some PNG icons and run again.")
        return False
    
    print(f"✅ Found {len(png_files)} PNG icons in icons/ directory")
    return True


def run_phase1():
    """Run Phase 1: Icon Ingestion & Vectorization"""
    print("\n🚀 PHASE 1: Icon Ingestion & Vectorization")
    print("=" * 50)
    
    # Check if we have icons to process
    if not check_icons_directory():
        return False
    
    # Step 1: Process icons and generate metadata
    print("\n📊 Step 1: Processing icons and generating metadata...")
    processor = IconProcessor()
    metadata_path = processor.run_ingestion()
    
    if not metadata_path:
        print("❌ Icon processing failed!")
        return False
    
    # Step 2: Generate vector embeddings
    print("\n🧠 Step 2: Generating vector embeddings...")
    try:
        embeddings_path = vectorize_from_metadata(metadata_path)
        if not embeddings_path:
            print("❌ Vectorization failed!")
            return False
    except Exception as e:
        print(f"❌ Error during vectorization: {e}")
        print("Continuing without embeddings...")
        embeddings_path = None
    
    print("\n✅ Phase 1 Complete!")
    print(f"📁 Metadata: {metadata_path}")
    if embeddings_path:
        print(f"🧠 Embeddings: {embeddings_path}")
    
    return True


def show_next_steps():
    """Show what's next in the development pipeline"""
    print("\n🎯 NEXT STEPS:")
    print("=" * 30)
    print("Phase 2: Database Storage")
    print("  - Create SQLite database")
    print("  - Store icon metadata and embeddings")
    print("  - Build API endpoints")
    print("\nPhase 3: Modern Web UI")
    print("  - Icon grid with hover effects")
    print("  - Responsive design")
    print("  - Download functionality")
    print("\nPhase 4: Search & Discovery")
    print("  - Exact text search")
    print("  - Tag-based filtering")
    print("\nPhase 5: Semantic Search")
    print("  - AI-powered similarity search")
    print("  - Concept-based queries")


def main():
    """Main application entry point"""
    print_banner()
    
    print("Welcome to the Icon Intelligence Portal!")
    print("This tool will process your PNG icons and prepare them for intelligent search.")
    
    # Check if we're in the right directory
    if not Path("icons").exists():
        print("\n📁 Setting up project structure...")
        os.makedirs("icons", exist_ok=True)
        os.makedirs("data", exist_ok=True)
        print("✅ Project structure created")
    
    # Run Phase 1
    success = run_phase1()
    
    if success:
        show_next_steps()
        
        print("\n🎉 Ready to build the next phase!")
        print("💡 You can now:")
        print("   - Add more icons to the icons/ folder")
        print("   - Re-run this script to process new icons")
        print("   - Start building the database and UI")
    else:
        print("\n❌ Phase 1 failed. Please check the errors above.")
        print("💡 Make sure you have PNG files in the icons/ folder")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Process interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1) 