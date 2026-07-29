from google import genai
import os
from dotenv import load_dotenv
load_dotenv()

print("Key found:", bool(os.getenv("GEMINI_API_KEY")))

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

models_to_test = [
   
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash-lite",
    "gemini-flash-latest"

]

for model in models_to_test:
    try:
        response = client.models.generate_content(
            model=model,
            contents="Say hello"
        )

        print(model, "✅ WORKING")
        print(response.text)

    except Exception as e:
        print(model, "❌ FAILED")
        print(str(e)[:300])