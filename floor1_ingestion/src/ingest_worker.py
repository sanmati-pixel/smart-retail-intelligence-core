# 1. SYSTEM IMPORTS: Bring in OS, time, database connection tools, and SQLAlchemy sessions
import os
import time
from database import SessionLocal, RetailDataIngestion

# 2. CORE TEXT CHUNKER LOGIC (Happy Path): A function to split massive text into small paragraphs
def chunk_text(text: str, chunk_size: int = 500, chunk_overlap: int = 50):
    """
    Slices a long retail document into small paragraphs.
    The overlap ensures terms near the margins aren't cut in half.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - chunk_overlap
    return chunks

# 3. BACKGROUND PROCESSING WORKER (Happy Path + Exception Path):
#    - Read incoming files asynchronously
#    - Try to chunk the data and save chunks to the database
#    - Catch any system crashes, log the errors to the database, and fail gracefully
# ==========================================
# LAYER 2: PROCESSOR ENGINE (Happy & Exception Paths)
# ==========================================
def process_retail_file(file_path: str):
    """
    Asynchronously processes a local file, tracks pipeline state,
    and commits slices safely to PostgreSQL.
    """
    db = SessionLocal()
    filename = os.path.basename(file_path)
    
    print(f"🔄 Starting background ingestion for: {filename}")
    
    try:
        # EXCEPTION PATH: Check if the file actually exists before reading
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Source data file missing at path: {file_path}")
            
        with open(file_path, "r", encoding="utf-8") as f:
            raw_data = f.read()
            
        # EXCEPTION PATH: Verify file is not empty text
        if not raw_data.strip():
            raise ValueError("Target file is completely empty.")

        # HAPPY PATH: Chunk the text
        text_chunks = chunk_text(raw_data)
        
        # HAPPY PATH: Loop chunks and stage them for saving
        for chunk in text_chunks:
            new_record = RetailDataIngestion(
                source_file=filename,
                raw_content=chunk,
                status="processed",
                error_log=None
            )
            db.add(new_record)
            
        # Write all records to the database at once
        db.commit()
        print(f"🚀 SUCCESS: Successfully processed {len(text_chunks)} chunks from {filename}!")

    except Exception as e:
        # EXCEPTION PATH: If anything breaks above, roll back database changes
        db.rollback()
        
        # Log the exact error to our resilience dashboard table instead of crashing
        error_record = RetailDataIngestion(
            source_file=filename,
            raw_content="INGESTION_FAILURE_DUMP",
            status="error",
            error_log=str(e)
        )
        db.add(error_record)
        db.commit()
        print(f"❌ PIPELINE ERROR logged for {filename}: {e}")
        
    finally:
        db.close()




if __name__ == "__main__":
    from database import init_db
    
    # 1. Force the database tables to build first
    print("📦 Creating local SQLite tables...")
    init_db()  
    
    # 2. Run the worker with the correct path relative to the 'src' folder
    print("🔄 Starting background ingestion...")
    process_retail_file("../../sample_catalog.txt")