import sys
import os

# Niche Tweak: Dynamically add Floor 2 source directory to Python path
# This allows us to orchestrate the router and search modules cleanly.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../floor2_intelligence/src')))

from router import RetailAgentRouter
from search_engine import RetailSearchEngine

class SmartRetailOrchestrator:
    def __init__(self):
        self.router = RetailAgentRouter()
        self.search_engine = RetailSearchEngine()

    def process_customer_message(self, user_query: str) -> str:
        print(f"\n--- 📥 Incoming Customer Query: \"{user_query}\" ---")
        
        # 1. Triage the query using our Floor 2 Router
        route_decision = self.router.route_query(user_query)
        target_route = route_decision["route"]
        
        print(f"🔀 Router Action: Directed to [{target_route.upper()}]")

        # 2. Execution Path Separation (RAG Logic)
        if target_route == "vector_search_engine":
            # Retrieve the factual retail chunks from Floor 1 via Floor 2 Search
            db_records = self.search_engine.search_products(user_query)
            
            if not db_records:
                return "AI Response: I couldn't find that specific item in our active inventory catalog right now. Let me know if you want me to check another product!"
            
            # Combine all found chunks into a unified context block
            context_block = "\n".join([f"- {rec.raw_content}" for rec in db_records])
            
            # Formulate the final Prompt Template for the LLM
            final_response = (
                f"✨ [AI Agent Response - Search Route Enforced]\n"
                f"Context Used for Reasoning:\n{context_block}\n\n"
                f"Answer: Based on our current floor inventory, we found matching items! "
                f"Here are the details from our catalog:\n"
                f"{''.join([f'📍 Source: {rec.source_file} | Data: {rec.raw_content.strip()}\n' for rec in db_records])}"
            )
            return final_response

        elif target_route == "structured_data_engine":
            return (
                f"✨ [AI Agent Response - Analytical Route Enforced]\n"
                f"Answer: I see you are looking to compare retail items or run a summary list. "
                f"Forwarding this query to our relational comparison generator matrix."
            )

        # 3. Fallback / Out of Scope Route Handling
        else:
            return (
                f"✨ [AI Agent Response - Out of Scope Route Enforced]\n"
                f"Answer: Hello! I'm your Smart Retail Assistant. I specialize in helping you find "
                f"products, check stock levels, or compare item specifications. How can I assist you on the store floor today?"
            )

if __name__ == "__main__":
    # Initialize the entire 3-floor integrated system
    orchestrator = SmartRetailOrchestrator()
    
    # Live execution test scenarios
    queries_to_test = [
        "Where can I find the organic almond milk?", 
        "Compare pricing on items vs features",       
        "Hey! What's up chatbot?"                     
    ]
    
    for query in queries_to_test:
        response = orchestrator.process_customer_message(query)
        print(response)