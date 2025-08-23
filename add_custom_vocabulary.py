"""
Simple Interface for Adding Custom Vocabulary
Add your custom terms and retag all 600 icons
"""

from custom_vocabulary_updater import CustomVocabularyUpdater

def add_your_custom_vocabulary():
    """Add your custom vocabulary terms here"""
    
    print("Custom Vocabulary Addition Interface")
    print("=" * 60)
    print("Add your custom vocabulary terms to improve icon tagging!")
    print()
    
    # Initialize the updater
    updater = CustomVocabularyUpdater()
    
    # ========================================
    # ADD YOUR CUSTOM VOCABULARY HERE
    # ========================================
    
    # Example 1: Add terms to existing categories
    print("Adding custom terms to existing categories...")
    
    # Add to technology category
    updater.add_custom_vocabulary(
        category="technology",
        terms=[
            "artificial_intelligence", "machine_learning", "blockchain", 
            "cybersecurity", "virtual_reality", "augmented_reality",
            "internet_of_things", "edge_computing", "quantum_computing",
            "api", "web_service", "rest_api", "graphql", "microservices","bug","bulb",
            "tools"
            ],
        description="Modern technology terms for better icon classification"
    )
    
    # Add to business_finance category
    updater.add_custom_vocabulary(
        category="business_finance",
        terms=[
            "startup", "entrepreneur", "venture_capital", "compliance",
            "risk_management", "mergers_acquisitions", "private_equity",
            "hedge_fund", "cryptocurrency", "fintech","binoculars","shelf",
            "calendar","briefcase","database","terminal","console","operating_system",
            "tie","scissors","pen","pencil","paper","book","notebook","chart",
            "rocket","ship","umbrella","customer_service","pencil"
        ],
        description="Business and finance terms for consultant presentations"
    )
    
    # Add to healthcare category
    updater.add_custom_vocabulary(
        category="healthcare",
        terms=[
            "pharmacy", "laboratory", "research", "clinical", "patient",
            "treatment", "therapy", "rehabilitation", "wellness", "prevention",
            "telemedicine", "digital_health", "health_analytics","brain",
            "heart","stethoscope","syringe","pill","medical_record","medical_report",
            "bandaid","cells","immunity","virus","bacteria","microscope",
            "nurse","doctor","hospital","clinic","ambulance","ambulance_light"
        ],
        description="Healthcare and medical terms for better icon classification"
    )
    
    # ========================================
    # ADD NEW CATEGORIES HERE
    # ========================================
    
    print("\nAdding new categories...")
    
    # Add transportation category
    updater.add_custom_category(
        category_name="transportation",
        terms=[
            "car", "bus", "train", "plane", "ship", "bike", "truck",
            "delivery", "shipping", "logistics", "supply_chain", "warehouse",
            "distribution", "fleet", "route", "navigation", "gps"
        ],
        description="Transportation and logistics icons"
    )
    
    # Add education category
    updater.add_custom_category(
        category_name="education",
        terms=[
            "book", "school", "university", "learn", "study", "class",
            "course", "training", "workshop", "seminar", "certification",
            "degree", "diploma", "academic", "research", "knowledge"
        ],
        description="Education and learning icons"
    )
    
    # Add entertainment category
    updater.add_custom_category(
        category_name="entertainment",
        terms=[
            "game", "music", "movie", "play", "fun", "entertain",
            "streaming", "podcast", "video", "animation", "gaming",
            "esports", "social_media", "content", "creative"
        ],
        description="Entertainment and media icons"
    )

    # Add geenral category
    updater.add_custom_category(
        category_name="general",
        terms=[
            "plug","home","ruler","coffee","tea","film","camera",
            "gps","map","waypoint","compass","globe","globe_light",
            "drums","3d","flask","mouse","pushpin","sale","alcohol",
            "seo","heart","twitter","abtest","piggybank","store","cart",
            "ticket","4k","controller","gamepad","curtains","sunglasses",
            "spline","font","airbrush","paint","palette","paint_roller"
        ],
        description="Entertainment and media icons"
    )
    
    # ========================================
    # ADD CUSTOM SYNONYMS HERE
    # ========================================
    
    print("\nAdding custom synonyms...")
    
    updater.add_custom_synonyms("startup", ["new_business", "emerging_company", "innovator"])
    updater.add_custom_synonyms("artificial_intelligence", ["AI", "machine_intelligence", "smart_system"])
    updater.add_custom_synonyms("blockchain", ["distributed_ledger", "crypto_technology", "web3"])
    updater.add_custom_synonyms("cybersecurity", ["security", "protection", "threat_prevention"])
    updater.add_custom_synonyms("venture_capital", ["VC", "investment", "funding"])
    
    # ========================================
    # SHOW SUMMARY
    # ========================================
    
    print("\n" + "="*60)
    updater.show_vocabulary_summary()
    
    return updater

def retag_with_custom_vocabulary():
    """Retag all 600 icons with the custom vocabulary"""
    
    print("\nReady to retag all 600 icons with custom vocabulary!")
    print("This will:")
    print("   - Backup current metadata")
    print("   - Create enhanced tagger with custom vocabulary")
    print("   - Process all 600 icons with new terms")
    print("   - Save enhanced results")
    print()
    
    # Get user confirmation
    response = input("Proceed with retagging? (y/n): ").lower().strip()
    
    if response in ['y', 'yes']:
        print("\nStarting retagging process...")
        
        # Add custom vocabulary first
        updater = add_your_custom_vocabulary()
        
        # Retag all icons
        result_path = updater.retag_icons_with_custom_vocabulary()
        
        if result_path:
            print(f"\nRetagging complete!")
            print(f"Results saved to: {result_path}")
            print(f"All 600 icons now tagged with enhanced vocabulary!")
        else:
            print("\nRetagging failed. Check the error messages above.")
    
    else:
        print("\nRetagging cancelled. You can run this function later.")

def main():
    """Main menu for custom vocabulary operations"""
    
    while True:
        print("\n" + "="*60)
        print("Custom Vocabulary Management")
        print("="*60)
        print("1. Add custom vocabulary terms")
        print("2. Show vocabulary summary")
        print("3. Retag all 600 icons with custom vocabulary")
        print("4. Exit")
        print()
        
        choice = input("Choose an option (1-4): ").strip()
        
        if choice == "1":
            print("\nAdding custom vocabulary...")
            updater = add_your_custom_vocabulary()
            
        elif choice == "2":
            print("\nShowing vocabulary summary...")
            updater = CustomVocabularyUpdater()
            updater.show_vocabulary_summary()
            
        elif choice == "3":
            retag_with_custom_vocabulary()
            
        elif choice == "4":
            print("\nGoodbye! Your custom vocabulary is ready for use.")
            break
            
        else:
            print("\nInvalid choice. Please select 1-4.")

if __name__ == "__main__":
    main()
