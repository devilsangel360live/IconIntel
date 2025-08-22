"""
Demo script for Enhanced Icon Tagger with BLIP-2 Integration
Shows the improvement over the previous enhanced system
"""

import json
from pathlib import Path
from enhanced_icon_tagger_blip import EnhancedIconTaggerBLIP
from enhanced_icon_tagger import EnhancedIconTagger


def demo_blip_integration():
    """Demonstrate the BLIP-2 integration"""
    print("🚀 Enhanced Icon Tagging with BLIP-2 Integration Demo")
    print("=" * 70)
    print("This demo shows how BLIP-2 improves tag generation")
    print("by providing more accurate, descriptive captions for icons.\n")
    
    # Initialize both systems
    print("🔄 Initializing systems...")
    try:
        blip_tagger = EnhancedIconTaggerBLIP()
        print("✅ BLIP-2-integrated system ready!")
    except Exception as e:
        print(f"❌ BLIP-2 system failed: {e}")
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
        
        # Get enhanced results (without BLIP-2)
        try:
            enhanced_result = enhanced_tagger.tag_icon(icon_path)
            if enhanced_result:
                enhanced_tags = enhanced_result.get('tags', [])[:5]
                enhanced_caption = enhanced_result.get('caption', 'N/A')
                print(f"📋 Enhanced System (without BLIP-2):")
                print(f"   Tags: {enhanced_tags}")
                print(f"   Caption: {enhanced_caption}")
            else:
                print(f"📋 Enhanced System: Failed to process")
        except Exception as e:
            print(f"📋 Enhanced System: Error - {e}")
        
        # Get BLIP-2-integrated results
        try:
            blip_result = blip_tagger.tag_icon(icon_path)
            if blip_result:
                blip_tags = blip_result.get('tags', [])[:5]
                blip_caption = blip_result.get('caption', 'N/A')
                blip_generated_caption = blip_result.get('blip_caption', 'N/A')
                blip_extracted_tags = blip_result.get('blip_tags', [])[:3]
                high_conf_tags = blip_result.get('high_confidence_tags', [])[:3]
                color_tags = blip_result.get('color_tags', [])
                category_tags = blip_result.get('category_tags', [])
                
                print(f"\n🚀 Enhanced System + BLIP-2:")
                print(f"   Tags: {blip_tags}")
                print(f"   Caption: {blip_caption}")
                print(f"   BLIP caption: {blip_generated_caption}")
                print(f"   BLIP extracted tags: {blip_extracted_tags}")
                print(f"   High-confidence: {high_conf_tags}")
                print(f"   Colors: {color_tags}")
                print(f"   Categories: {category_tags}")
                
                # Show improvement
                if enhanced_result and blip_result:
                    enhanced_set = set(enhanced_result.get('tags', [])[:5])
                    blip_set = set(blip_tags)
                    common = enhanced_set.intersection(blip_set)
                    new_tags = len(blip_set - enhanced_set)
                    blip_contribution = len(set(blip_extracted_tags) & blip_set)
                    
                    print(f"\n📊 Analysis:")
                    print(f"   Common tags: {len(common)}")
                    print(f"   New tags: {new_tags}")
                    print(f"   BLIP contribution: {blip_contribution}")
                    print(f"   Overall improvement: {'High' if new_tags > 2 else 'Medium' if new_tags > 0 else 'Low'}")
                
            else:
                print(f"\n🚀 BLIP-2 System: Failed to process")
        except Exception as e:
            print(f"\n🚀 BLIP-2 System: Error - {e}")
        
        print("\n" + "=" * 70 + "\n")
    
    print("✅ Demo complete!")
    print("\n💡 Key improvements with BLIP-2:")
    print("   • More descriptive caption generation")
    print("   • Better understanding of icon content")
    print("   • Enhanced tag extraction from captions")
    print("   • Improved ensemble tag selection")
    print("   • Better context awareness")


def show_blip_capabilities():
    """Show BLIP-2 capabilities"""
    print("\n🤖 BLIP-2 Capabilities")
    print("=" * 40)
    
    try:
        tagger = EnhancedIconTaggerBLIP()
        
        print(f"Total vocabulary terms: {len(tagger.all_vocabulary_terms)}")
        print(f"Categories: {len(tagger.controlled_vocabulary)}")
        print(f"Models integrated: 3 (OpenCLIP, SentenceTransformer, BLIP-2)")
        
        print("\nIntegration benefits:")
        print("  • BLIP-2: Generates descriptive, accurate captions")
        print("  • OpenCLIP: Provides semantic similarity scoring")
        print("  • SentenceTransformer: Text embedding support")
        print("  • Ensemble: Combines all methods for optimal results")
        
    except Exception as e:
        print(f"Error: {e}")


def test_single_icon_blip(icon_path: str):
    """Test BLIP-2 integration on a single icon"""
    print(f"\n🔍 Testing BLIP-2 integration on: {Path(icon_path).name}")
    print("=" * 60)
    
    try:
        tagger = EnhancedIconTaggerBLIP()
        result = tagger.tag_icon(Path(icon_path))
        
        if result:
            print(f"✅ BLIP-2 processing successful!")
            print(f"📋 Tags: {result.get('tags', [])}")
            print(f"🤖 BLIP caption: {result.get('blip_caption', 'N/A')}")
            print(f"🏷️  BLIP extracted tags: {result.get('blip_tags', [])}")
            print(f"🎯 High-confidence: {result.get('high_confidence_tags', [])}")
            print(f"🎨 Colors: {result.get('color_tags', [])}")
            print(f"📂 Categories: {result.get('category_tags', [])}")
            print(f"📝 Final caption: {result.get('caption', 'N/A')}")
        else:
            print("❌ BLIP-2 processing failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main demo function"""
    print("🧪 Enhanced Icon Tagger with BLIP-2 Demo")
    print("=" * 70)
    
    # Show BLIP-2 capabilities
    show_blip_capabilities()
    
    # Run demo
    demo_blip_integration()
    
    # Test single icon if requested
    icons_dir = Path("icons")
    if icons_dir.exists():
        png_files = list(icons_dir.glob("*.png"))
        if png_files:
            print(f"\n❓ Test BLIP-2 on a specific icon? (y/n): ", end="")
            try:
                user_input = input().lower().strip()
                if user_input in ['y', 'yes']:
                    test_single_icon_blip(str(png_files[0]))
            except KeyboardInterrupt:
                print("\n👋 Demo interrupted by user")
    
    print("\n🎉 BLIP-2 integration demo finished!")
    print("The enhanced system now provides optimal icon tagging using multiple AI models.")


if __name__ == "__main__":
    main() 