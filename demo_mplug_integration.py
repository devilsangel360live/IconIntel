"""
Demo script for Enhanced Icon Tagger with mPLUG-Tag2Text Integration
Shows the improvement over the previous enhanced system
"""

import json
from pathlib import Path
from enhanced_icon_tagger_mplug import EnhancedIconTaggerMPlug
from enhanced_icon_tagger import EnhancedIconTagger


def demo_mplug_integration():
    """Demonstrate the mPLUG-Tag2Text integration"""
    print("🚀 Enhanced Icon Tagging with mPLUG-Tag2Text Integration Demo")
    print("=" * 70)
    print("This demo shows how mPLUG-Tag2Text improves tag generation")
    print("by providing more accurate, concise tags for icons.\n")
    
    # Initialize both systems
    print("🔄 Initializing systems...")
    try:
        mplug_tagger = EnhancedIconTaggerMPlug()
        print("✅ mPLUG-integrated system ready!")
    except Exception as e:
        print(f"❌ mPLUG system failed: {e}")
        return
    
    try:
        enhanced_tagger = EnhancedIconTagger()
        print("✅ Enhanced system ready!")
    except Exception as e:
        print(f"❌ Enhanced system failed: {e}")
        return
    
    # Get some test icons
    icons_dir = Path("icons")
    if not icons_dir.exists():
        print("❌ Icons directory not found")
        return
    
    # Test with different icon types
    test_icons = [
        "icon_Healthcare-1.png",      # Healthcare icon
        "icon_Business-100.png",      # Business icon  
        "icon_Technology-200.png",    # Technology icon
        "icon_Security-300.png"       # Security icon
    ]
    
    # Find actual icons that exist
    available_icons = []
    for test_icon in test_icons:
        icon_path = icons_dir / test_icon
        if icon_path.exists():
            available_icons.append(icon_path)
        else:
            # Find a similar icon
            for icon_file in icons_dir.glob("*.png"):
                if test_icon.split('-')[0].lower() in icon_file.name.lower():
                    available_icons.append(icon_file)
                    break
    
    if not available_icons:
        print("❌ No suitable test icons found")
        return
    
    print(f"✅ Found {len(available_icons)} test icons\n")
    
    # Test each icon
    for i, icon_path in enumerate(available_icons, 1):
        print(f"🎯 Test {i}: {icon_path.name}")
        print("-" * 50)
        
        # Get enhanced results (without mPLUG)
        try:
            enhanced_result = enhanced_tagger.tag_icon(icon_path)
            if enhanced_result:
                enhanced_tags = enhanced_result.get('tags', [])[:5]
                enhanced_caption = enhanced_result.get('caption', 'N/A')
                print(f"📋 Enhanced System (without mPLUG):")
                print(f"   Tags: {enhanced_tags}")
                print(f"   Caption: {enhanced_caption}")
            else:
                print(f"📋 Enhanced System: Failed to process")
        except Exception as e:
            print(f"📋 Enhanced System: Error - {e}")
        
        # Get mPLUG-integrated results
        try:
            mplug_result = mplug_tagger.tag_icon(icon_path)
            if mplug_result:
                mplug_tags = mplug_result.get('tags', [])[:5]
                mplug_caption = mplug_result.get('caption', 'N/A')
                mplug_generated = mplug_result.get('mplug_tags', [])[:3]
                high_conf_tags = mplug_result.get('high_confidence_tags', [])[:3]
                color_tags = mplug_result.get('color_tags', [])
                category_tags = mplug_result.get('category_tags', [])
                
                print(f"\n🚀 Enhanced System + mPLUG-Tag2Text:")
                print(f"   Tags: {mplug_tags}")
                print(f"   Caption: {mplug_caption}")
                print(f"   mPLUG generated: {mplug_generated}")
                print(f"   High-confidence: {high_conf_tags}")
                print(f"   Colors: {color_tags}")
                print(f"   Categories: {category_tags}")
                
                # Show improvement
                if enhanced_result and mplug_result:
                    enhanced_set = set(enhanced_result.get('tags', [])[:5])
                    mplug_set = set(mplug_tags)
                    common = enhanced_set.intersection(mplug_set)
                    new_tags = len(mplug_set - enhanced_set)
                    mplug_contribution = len(set(mplug_generated) & mplug_set)
                    
                    print(f"\n📊 Analysis:")
                    print(f"   Common tags: {len(common)}")
                    print(f"   New tags: {new_tags}")
                    print(f"   mPLUG contribution: {mplug_contribution}")
                    print(f"   Overall improvement: {'High' if new_tags > 2 else 'Medium' if new_tags > 0 else 'Low'}")
                
            else:
                print(f"\n🚀 mPLUG System: Failed to process")
        except Exception as e:
            print(f"\n🚀 mPLUG System: Error - {e}")
        
        print("\n" + "=" * 70 + "\n")
    
    print("✅ Demo complete!")
    print("\n💡 Key improvements with mPLUG-Tag2Text:")
    print("   • More accurate tag generation")
    print("   • Better understanding of icon content")
    print("   • Concise, readable tags")
    print("   • Enhanced ensemble tag selection")
    print("   • Reduced tag drift and noise")


def show_mplug_capabilities():
    """Show mPLUG-Tag2Text capabilities"""
    print("\n🤖 mPLUG-Tag2Text Capabilities")
    print("=" * 40)
    
    try:
        tagger = EnhancedIconTaggerMPlug()
        
        print(f"Total vocabulary terms: {len(tagger.all_vocabulary_terms)}")
        print(f"Categories: {len(tagger.controlled_vocabulary)}")
        print(f"Models integrated: 3 (OpenCLIP, SentenceTransformer, mPLUG-Tag2Text)")
        
        print("\nIntegration benefits:")
        print("  • mPLUG-Tag2Text: Generates accurate, concise tags")
        print("  • OpenCLIP: Provides semantic similarity scoring")
        print("  • SentenceTransformer: Text embedding support")
        print("  • Ensemble: Combines all methods for optimal results")
        
    except Exception as e:
        print(f"Error: {e}")


def test_single_icon_mplug(icon_path: str):
    """Test mPLUG integration on a single icon"""
    print(f"\n🔍 Testing mPLUG integration on: {Path(icon_path).name}")
    print("=" * 60)
    
    try:
        tagger = EnhancedIconTaggerMPlug()
        result = tagger.tag_icon(Path(icon_path))
        
        if result:
            print(f"✅ mPLUG processing successful!")
            print(f"📋 Tags: {result.get('tags', [])}")
            print(f"🤖 mPLUG generated: {result.get('mplug_tags', [])}")
            print(f"🎯 High-confidence: {result.get('high_confidence_tags', [])}")
            print(f"🎨 Colors: {result.get('color_tags', [])}")
            print(f"📂 Categories: {result.get('category_tags', [])}")
            print(f"📝 Caption: {result.get('caption', 'N/A')}")
        else:
            print("❌ mPLUG processing failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main demo function"""
    print("🧪 Enhanced Icon Tagger with mPLUG-Tag2Text Demo")
    print("=" * 70)
    
    # Show mPLUG capabilities
    show_mplug_capabilities()
    
    # Run demo
    demo_mplug_integration()
    
    # Test single icon if requested
    icons_dir = Path("icons")
    if icons_dir.exists():
        png_files = list(icons_dir.glob("*.png"))
        if png_files:
            print(f"\n❓ Test mPLUG on a specific icon? (y/n): ", end="")
            try:
                user_input = input().lower().strip()
                if user_input in ['y', 'yes']:
                    test_single_icon_mplug(str(png_files[0]))
            except KeyboardInterrupt:
                print("\n👋 Demo interrupted by user")
    
    print("\n🎉 mPLUG integration demo finished!")
    print("The enhanced system now provides optimal icon tagging using multiple AI models.")


if __name__ == "__main__":
    main() 