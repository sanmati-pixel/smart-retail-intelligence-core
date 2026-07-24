import re

class RetailAgentRouter:
    def __init__(self):
        # Pre-compile regular expressions for ultra-fast intent classification
        self.support_patterns = re.compile(
            r'\b(where|find|aisle|floor|located|buy|stock|have|available|get)\b', 
            re.IGNORECASE
        )
        self.analytical_patterns = re.compile(
            r'\b(compare|difference|versus|vs|all|list|summary|best|cheapest|features)\b', 
            re.IGNORECASE
        )

    def route_query(self, user_query: str) -> dict:
        clean_query = user_query.strip()
        
        if not clean_query:
            return {
                "route": "out_of_scope",
                "reason": "Empty string provided.",
                "action": "Prompt user for meaningful input."
            }

        # Route A: Complex Analytical/Comparison Engine
        if self.analytical_patterns.search(clean_query):
            return {
                "route": "structured_data_engine",
                "reason": "Query requests comparison, listing, or cross-product analysis.",
                "action": "Forward to relational query aggregator."
            }

        # Route B: Local Support / Vector Search Database Retrieval
        if self.support_patterns.search(clean_query):
            return {
                "route": "vector_search_engine",
                "reason": "Query requests location, availability, or direct product retrieval.",
                "action": "Trigger similarity search against SQLite database chunks."
            }

        # Route C: Direct Conversational Fallback / Out of Scope
        return {
            "route": "out_of_scope",
            "reason": "General conversation or query contains no recognizable retail intent indicators.",
            "action": "Generate direct conversational response."
        }

if __name__ == "__main__":
    router = RetailAgentRouter()
    
    test_queries = [
        "Where can I find the organic almond milk?",
        "Compare the features of all running shoes vs walking shoes.",
        "Hello, how is the weather today?",
        ""
    ]
    
    print("🤖 Running AI Router classification tests...\n")
    for query in test_queries:
        result = router.route_query(query)
        print(f"Query: \"{query}\"")
        print(f"Mapped Route ➡️ {result['route'].upper()}")
        print(f"Reasoning: {result['reason']}\n---")