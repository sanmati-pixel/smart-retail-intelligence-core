import os
from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

# 1. Base directory setups for clean absolute paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'retail.db')}"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# 2. RESTORE MODEL: This class must exist here so files can import it!
class RetailDataIngestion(Base):
    __tablename__ = "retail_data_ingestion"

    id = Column(Integer, primary_key=True, index=True)
    source_file = Column(String(255), nullable=False)
    raw_content = Column(Text, nullable=False)
    status = Column(String(50), default="pending")
    error_log = Column(Text, nullable=True)

def init_db():
    # Fix: Changed create_base_all to create_all
    Base.metadata.create_all(bind=engine)