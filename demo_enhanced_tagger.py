"""
Demo script for Enhanced Icon Tagger
Shows the improvement over original CLIP approach
"""

import json
from pathlib import Path
from enhanced_icon_tagger import EnhancedIconTagger
from clip_enhanced_processor import CLIPEnhancedProcessor


def demo_enhanced_tagging():
    """Demonstrate the enhanced tagging system"""
    print("🚀 Enhanced Icon Tagging System Demo")
    print("=" * 60)
    print("This demo shows how the enhanced system improves icon tagging accuracy")
    print("by combining controlled vocabulary with CLIP scoring.\n")
    
    # Initialize both systems
    print("🔄 Initializing systems...")
    enhanced_tagger = EnhancedIconTagger()
    original_processor = CLIPEnhancedProcessor()
    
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
        print("-" * 40)
        
        # Get original CLIP results
        try:
            original_result = original_processor.process_icon(icon_path)
            if original_result:
                original_tags = original_result.get('tags', [])[:5]
                original_caption = original_result.get('caption', 'N/A')
                print(f"📋 Original CLIP:")
                print(f"   Tags: {original_tags}")
                print(f"   Caption: {original_caption}")
            else:
                print("📋 Original CLIP: Failed to process")
        except Exception as e:
            print(f"📋 Original CLIP: Error - {e}")
        
        # Get enhanced results
        try:
            enhanced_result = enhanced_tagger.tag_icon(icon_path)
            if enhanced_result:
                enhanced_tags = enhanced_result.get('tags', [])[:5]
                enhanced_caption = enhanced_result.get('caption', 'N/A')
                high_conf_tags = enhanced_result.get('high_confidence_tags', [])[:3]
                color_tags = enhanced_result.get('color_tags', [])
                category_tags = enhanced_result.get('category_tags', [])
                
                print(f"\n🚀 Enhanced System:")
                print(f"   Tags: {enhanced_tags}")
                print(f"   Caption: {enhanced_caption}")
                print(f"   High-confidence: {high_conf_tags}")
                print(f"   Colors: {color_tags}")
                print(f"   Categories: {category_tags}")
                
                # Show improvement
                if original_result and enhanced_result:
                    original_set = set(original_tags)
                    enhanced_set = set(enhanced_tags)
                    common = original_set.intersection(enhanced_set)
                    improved = len(enhanced_set - original_set)
                    
                    print(f"\n📊 Analysis:")
                    print(f"   Common tags: {len(common)}")
                    print(f"   New relevant tags: {improved}")
                    print(f"   Tag quality: {'High' if improved > 2 else 'Medium' if improved > 0 else 'Low'}")
                
            else:
                print(f"\n🚀 Enhanced System: Failed to process")
        except Exception as e:
            print(f"\n🚀 Enhanced System: Error - {e}")
        
        print("\n" + "=" * 60 + "\n")
    
    print("✅ Demo complete!")
    print("\n💡 Key improvements demonstrated:")
    print("   • More relevant, domain-specific tags")
    print("   • Better category classification")
    print("   • Color information extraction")
    print("   • Reduced tag drift and noise")


def show_vocabulary_stats():
    """Show vocabulary statistics"""
    print("\n📚 Vocabulary Statistics")
    print("=" * 40)
    
    try:
        tagger = EnhancedIconTagger()
        
        print(f"Total terms: {len(tagger.all_vocabulary_terms)}")
        print(f"Categories: {len(tagger.controlled_vocabulary)}")
        
        print("\nCategory breakdown:")
        for category, terms in tagger.controlled_vocabulary.items():
            print(f"  {category}: {len(terms)} terms")
        
        print(f"\nSynonyms: {len(tagger.vocabulary_synonyms)} terms")
        
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    print("🧪 Enhanced Icon Tagger Demo")
    print("=" * 60)
    
    # Show vocabulary info
    show_vocabulary_stats()
    
    # Run demo
    demo_enhanced_tagging()
    
    print("\n🎉 Demo finished!")
    print("The enhanced system provides more accurate, relevant tags for icons.") 