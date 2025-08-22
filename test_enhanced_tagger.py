"""
Test script for Enhanced Icon Tagger
Compares the new controlled vocabulary + CLIP approach with original CLIP
"""

import json
from pathlib import Path
from enhanced_icon_tagger import EnhancedIconTagger
from clip_enhanced_processor import CLIPEnhancedProcessor


def test_single_icon_comparison(icon_path: str):
    """Compare tagging results for a single icon"""
    print(f"\n🔍 Testing icon: {Path(icon_path).name}")
    print("=" * 60)
    
    # Test original CLIP approach
    print("\n📋 Original CLIP Approach:")
    try:
        original_processor = CLIPEnhancedProcessor()
        original_result = original_processor.process_icon(Path(icon_path))
        if original_result:
            print(f"   Tags: {original_result.get('tags', [])[:5]}")
            print(f"   Caption: {original_result.get('caption', 'N/A')}")
            print(f"   Confidence: {original_result.get('clip_analysis', {}).get('confidence', 'N/A')}")
        else:
            print("   ❌ Failed to process")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test enhanced approach
    print("\n🚀 Enhanced Vocabulary + CLIP Approach:")
    try:
        enhanced_tagger = EnhancedIconTagger()
        enhanced_result = enhanced_tagger.tag_icon(Path(icon_path))
        if enhanced_result:
            print(f"   Tags: {enhanced_result.get('tags', [])[:5]}")
            print(f"   Caption: {enhanced_result.get('caption', 'N/A')}")
            print(f"   High-confidence tags: {enhanced_result.get('high_confidence_tags', [])[:3]}")
            print(f"   Color tags: {enhanced_result.get('color_tags', [])}")
            print(f"   Category tags: {enhanced_result.get('category_tags', [])}")
            
            # Show CLIP scores for top terms
            clip_scores = enhanced_result.get('clip_scores', {})
            if clip_scores:
                print(f"   Top CLIP scores:")
                for term, score in list(clip_scores.items())[:3]:
                    print(f"     {term}: {score:.3f}")
        else:
            print("   ❌ Failed to process")
    except Exception as e:
        print(f"   ❌ Error: {e}")


def test_batch_comparison():
    """Compare batch processing results"""
    print("\n🔄 Testing Batch Processing Comparison")
    print("=" * 60)
    
    icons_dir = Path("icons")
    if not icons_dir.exists():
        print("❌ Icons directory not found")
        return
    
    # Get first few icons for testing
    png_files = list(icons_dir.glob("*.png"))[:3]
    if not png_files:
        print("❌ No PNG files found")
        return
    
    print(f"📁 Testing with {len(png_files)} icons...")
    
    for icon_path in png_files:
        test_single_icon_comparison(str(icon_path))
        print("\n" + "-" * 40)


def show_vocabulary_info():
    """Show information about the controlled vocabulary"""
    print("\n📚 Controlled Vocabulary Information")
    print("=" * 60)
    
    try:
        tagger = EnhancedIconTagger()
        
        print(f"🏷️  Total vocabulary terms: {len(tagger.all_vocabulary_terms)}")
        print(f"📂 Categories: {len(tagger.controlled_vocabulary)}")
        
        print("\n📋 Category breakdown:")
        for category, terms in tagger.controlled_vocabulary.items():
            print(f"   {category}: {len(terms)} terms")
        
        print(f"\n🔄 Synonyms available for: {len(tagger.vocabulary_synonyms)} terms")
        
        # Show some example synonyms
        print("\n💡 Example synonyms:")
        for term, synonyms in list(tagger.vocabulary_synonyms.items())[:5]:
            print(f"   {term}: {', '.join(synonyms[:3])}")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main test function"""
    print("🧪 Enhanced Icon Tagger Test Suite")
    print("=" * 60)
    
    # Check if icons directory exists
    icons_dir = Path("icons")
    if not icons_dir.exists():
        print("❌ Icons directory not found. Please add PNG files to 'icons/' folder.")
        return
    
    png_files = list(icons_dir.glob("*.png"))
    if not png_files:
        print("❌ No PNG files found in icons directory.")
        return
    
    print(f"✅ Found {len(png_files)} PNG icons")
    
    # Show vocabulary information
    show_vocabulary_info()
    
    # Test with first icon
    if png_files:
        print(f"\n🎯 Testing with first icon: {png_files[0].name}")
        test_single_icon_comparison(str(png_files[0]))
    
    # Ask user if they want to test more
    print(f"\n❓ Test more icons? (y/n): ", end="")
    try:
        user_input = input().lower().strip()
        if user_input in ['y', 'yes']:
            test_batch_comparison()
    except KeyboardInterrupt:
        print("\n👋 Test interrupted by user")
    
    print("\n✅ Test complete!")


if __name__ == "__main__":
    main() 