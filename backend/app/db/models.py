from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from datetime import datetime
from .database import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String, unique=True, index=True)
    server_id = Column(String, index=True)
    pattern_category = Column(String, index=True)
    subject = Column(String)
    description = Column(Text)
    resolution_summary = Column(Text)
    error_codes = Column(String)
    is_manual_entry = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

# For extracted context chunks
class Chunk(Base):
    __tablename__ = "chunks"
    
    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String, unique=True, index=True)
    server_id = Column(String)
    pattern_label = Column(String)
    issue_chunk = Column(Text)
    resolution_chunk = Column(Text)
