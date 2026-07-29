import sys
import os
from dotenv import load_dotenv

load_dotenv()
from google import genai
from google.genai import types

# Keep your Niche Tweak: Dynamically add Floor 2 source directory to Python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../floor2_intelligence/src')))

from router import RetailAgentRouter
from search_engine import RetailSearchEngine

class SmartRetailOrchestrator:
    def __init__(self):
        self.router = RetailAgentRouter()
        self.search_engine = RetailSearchEngine()

        # Initialize the GenAI SDK client
        import os
        print("GEMINI_API_KEY =", os.getenv("GEMINI_API_KEY"))

        self.client = genai.Client(
            api_key=os.getenv("GEMINI_API_KEY")
        )

        # Enforce the system persona globally across processing tasks
        self.system_instruction = """
        You are NovaMart's Smart Retail Assistant. You synthesize raw catalog records,
        inventory status data, or comparison sheets into clear, friendly responses for customers.
        Always cite the item availability clearly based exactly on the context provided. Do not hallucinate.
        """

    def process_customer_message(self, user_query: str) -> str:
        # 1. Triage the query using your Floor 2 Router
        route_decision = self.router.route_query(user_query)
        target_route = route_decision["route"]
        
        print(f"\n[System Log] 🔀 Router Action: Directed to [{target_route.upper()}]")

        # 2. Vector Search Engine (RAG Route with LLM synthesis)
        if target_route == "vector_search_engine":
            db_records = self.search_engine.search_products(user_query)
            
            if not db_records:
                return "🤖 Bot: I couldn't find that specific item in our active inventory catalog right now. Let me know if you want me to check another product!"
            
            # Combine raw database chunks into a context block
            context_block = "\n".join([f"Source: {rec.source_file} | Data: {rec.raw_content.strip()}" for rec in db_records])
            
            # Use Gemini to turn the raw text chunk into a natural customer answer
            rag_prompt = f"""
            The customer asked: "{user_query}"
            
            Use ONLY the following verified store inventory context to answer their query:
            {context_block}
            """
            
            response = self.client.models.generate_content(
                model="gemini-flash-latest",
                contents=rag_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=self.system_instruction,
                    temperature=0.3 # Lower temperature ensures strict adherence to DB facts
                )
            )
            return f"🤖 Bot (Search Route Mode):\n{response.text}"

        # 3. Structured Data Engine (Analytical / Grid Route)
        elif target_route == "structured_data_engine":
            # Pass to Gemini to generate an analytical comparison framework
            analysis_prompt = f"The customer wants to compare or analyze retail data: '{user_query}'. Build a concise comparison matrix outline based on general store standards."
            
            response = self.client.models.generate_content(
                model="gemini-flash-latest",
                contents=analysis_prompt,
                config=types.GenerateContentConfig(system_instruction=self.system_instruction)
            )
            return f"🤖 Bot (Analytical Route Mode):\n{response.text}"

        # 4. Fallback / Out of Scope Route Handling
        else:
            fallback_prompt = f"Handle this casual or out of scope interaction politely: '{user_query}'"
            response = self.client.models.generate_content(
                model="gemini-flash-latest",
                contents=fallback_prompt,
                config=types.GenerateContentConfig(system_instruction=self.system_instruction)
            )
            return f"🤖 Bot:\n{response.text}"

if __name__ == "__main__":
    # Ensure environment key check is clean locally
    if not os.environ.get("GEMINI_API_KEY"):
        print("❌ Error: GEMINI_API_KEY environment variable is missing.")
        print("Please run: $env:GEMINI_API_KEY=\"your_key\" (PowerShell) or set GEMINI_API_KEY=your_key (CMD) first.")
        sys.exit(1)

    orchestrator = SmartRetailOrchestrator()
    
    print("====================================================")
    print("🛒 NovaMart Orchestration Engine Online.")
    print("Ask inventory questions, comparisons, or chat freely.")
    print("Type 'quit', 'exit', or 'bye' to shut down the orchestrator.")
    print("====================================================\n")
    
    # Continuous local session interaction
    while True:
        try:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("\n🛒 Closing core orchestration engine. Goodbye!")
                break
            if not user_input:
                continue
                
            response = orchestrator.process_customer_message(user_input)
            print(f"\n{response}")
            print("-" * 40)
            
        except KeyboardInterrupt:
            print("\n🛒 Session terminated via hotkey.")
            break
        except Exception as e:
            print(f"\n❌ Pipeline runtime error: {e}")
            break