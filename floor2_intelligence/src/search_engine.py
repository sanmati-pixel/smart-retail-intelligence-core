import sys
import os

# Niche Tweak: Dynamically add the Floor 1 directory to the Python path 
# so we can reuse the database model we already built without duplicating code.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../floor1_ingestion/src')))

from database import SessionLocal, RetailDataIngestion

class RetailSearchEngine:
    def __init__(self):
        self.db = SessionLocal()

    def search_products(self, query_text: str, limit: int = 3):
        """
        Scans the SQLite ingestion table for chunks matching the user's intent.
        """
        print(f"🔍 Scanning SQLite database for: '{query_text}'...")
        
        # Extract core keywords from the query string to search against product logs
        keywords = [word.strip() for word in query_text.split() if len(word) > 3]
        
        if not keywords:
            return []

        # Build a dynamic SQL query using SQLAlchemy's LIKE operator
        db_query = self.db.query(RetailDataIngestion).filter(RetailDataIngestion.status == "processed")
        
        # Apply filters for each keyword found
        for keyword in keywords:
            db_query = db_query.filter(RetailDataIngestion.raw_content.like(f"%{keyword}%"))
            
        results = db_query.limit(limit).all()
        return results

if __name__ == "__main__":
    searcher = RetailSearchEngine()
    
    # Test lookups matching terms inside your sample_catalog.txt
    test_search = "almond milk"
    matches = searcher.search_products(test_search)
    
    print(f"\n🚀 Found {len(matches)} matching database record(s):")
    for match in matches:
        print(f"📄 Source File: {match.source_file}")
        print(f"📝 Content Snippet: {match.raw_content[:150]}...\n---")