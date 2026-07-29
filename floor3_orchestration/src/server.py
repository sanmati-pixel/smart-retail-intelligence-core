import sys
import os
import io
import torch
from contextlib import asynccontextmanager 
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from PIL import Image
import whisper
import traceback
# Point to Tesseract binary path if on Windows
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Dynamically add Floor 3 src to path to import our Orchestrator cleanly
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from app import SmartRetailOrchestrator

# Create a global placeholder for the audio model
audio_model = None
orchestrator = SmartRetailOrchestrator()

# Use a lifespan function to load the model AFTER the server binds cleanly
@asynccontextmanager
async def lifespan(app: FastAPI):
    global audio_model
    print("⏳ Uvicorn bound successfully. Loading local OpenAI Whisper engine (base model)...")
    audio_model = whisper.load_model("base")
    print("✅ Whisper Engine successfully loaded on local machine without event loop collision.")
    yield
    # Clean up on shutdown if necessary
    print("Shutting down Whisper engine...")

# Pass the lifespan to your FastAPI initialization
app = FastAPI(
    title="Smart Retail Intelligence API Core",
    description="Production-ready multimodal backend services for AI agent routing and context injection.",
    version="2.0.0",
    lifespan=lifespan
)

class TextQueryRequest(BaseModel):
    query: str

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "Smart Retail Multimodal Core V2",
        "engines_active": ["Local Whisper ASR", "Tesseract OCR", "Orchestrator Matrix"]
    }

@app.post("/chat/multimodal")
async def process_combined_multimodal_input(
    text_query: str = Form(None),
    image: UploadFile = File(None), 
    audio: UploadFile = File(None)
):
    """
    Unified Multimodal Matrix V2: Processes Text, Real OCR, and Real Local Whisper Audio Streams
    """
    global audio_model
    extracted_text_segments = []
    response_payload = {"status": "success", "processed_inputs": {}}

    # 1. Process Text Component
    if text_query and text_query.strip():
        extracted_text_segments.append(text_query.strip())
        response_payload["processed_inputs"]["text"] = text_query.strip()

    # 2. Process Image Component (Real OCR Engine)
    if image:
        try:
            image_bytes = await image.read()
            pil_image = Image.open(io.BytesIO(image_bytes))
            
            # Safe wrapper execution for Tesseract Windows binary pathing
            try:
                ocr_text = pytesseract.image_to_string(pil_image).strip()
                if ocr_text:
                    extracted_text_segments.append(f"[Extracted Image Text/Context: {ocr_text}]")
                    response_payload["processed_inputs"]["image_ocr"] = ocr_text
                else:
                    response_payload["processed_inputs"]["image_ocr"] = "[No text detected in image]"
            except Exception as tesseract_err:
                # Safe fallback if local Tesseract path is unconfigured
                fallback_msg = f"[Image uploaded: {image.filename} - OCR bypassed because local Tesseract engine path is unconfigured]"
                extracted_text_segments.append(fallback_msg)
                response_payload["processed_inputs"]["image_ocr"] = fallback_msg
                
        except Exception as e:
            response_payload["processed_inputs"]["image_ocr"] = f"OCR Error: {str(e)}"

    # 3. Process Audio Component (Whisper Engine)
    if audio:
        if audio_model is None:
            raise HTTPException(status_code=503, detail="Audio transcription engine is not fully initialized yet.")
        try:
            temp_audio_path = f"temp_{audio.filename}"
            with open(temp_audio_path, "wb") as f:
                f.write(await audio.read())
            
            whisper_result = audio_model.transcribe(temp_audio_path)
            transcribed_text = whisper_result.get("text", "").strip()
            
            if os.path.exists(temp_audio_path):
                os.remove(temp_audio_path)
                
            if transcribed_text:
                extracted_text_segments.append(transcribed_text)
                response_payload["processed_inputs"]["audio_transcript"] = transcribed_text
            else:
                response_payload["processed_inputs"]["audio_transcript"] = "[No clear speech transcribed]"
        except Exception as e:
            response_payload["processed_inputs"]["audio_transcript"] = f"Whisper Error: {str(e)}"

    # 4. Final Aggregation Layer & AI Orchestration Routing Matrix
    if not extracted_text_segments:
        raise HTTPException(
            status_code=400,
            detail="You must provide a text query, an image, or an audio file."
        )

    unified_prompt = " ".join(extracted_text_segments)

    # 5. Call Orchestrator
    try:
        ai_response = orchestrator.process_customer_message(unified_prompt)

        response_payload["unified_prompt_sent_to_agent"] = unified_prompt
        response_payload["ai_agent_response"] = ai_response

        return response_payload

    except Exception as e:
        import traceback
        traceback.print_exc()

        print("\n========== ERROR DETAILS ==========")
        print(type(e).__name__)
        print(str(e))
        print("===================================\n")

        raise  