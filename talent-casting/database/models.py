from sqlalchemy import Column, String, DateTime, Numeric, Boolean, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from database.connection import Base

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    genre = Column(String(100))
    status = Column(String(50), default='active')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    scripts = relationship("Script", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="project", cascade="all, delete-orphan")

class Script(Base):
    __tablename__ = "scripts"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id', ondelete='CASCADE'))
    filename = Column(String(255))
    content_text = Column(Text)
    analysis_data = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="scripts")
    roles = relationship("Role", back_populates="script", cascade="all, delete-orphan")

class Role(Base):
    __tablename__ = "roles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    script_id = Column(UUID(as_uuid=True), ForeignKey('scripts.id', ondelete='CASCADE'))
    character_name = Column(String(255))
    importance = Column(String(50))
    requirements = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    script = relationship("Script", back_populates="roles")
    candidates = relationship("Candidate", back_populates="role", cascade="all, delete-orphan")

class Candidate(Base):
    __tablename__ = "candidates"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    role_id = Column(UUID(as_uuid=True), ForeignKey('roles.id', ondelete='CASCADE'))
    talent_id = Column(String(100))
    talent_name = Column(String(255))
    match_score = Column(Numeric(3, 2))
    ranking = Column(Numeric)
    match_reasoning = Column(Text)
    is_shortlisted = Column(Boolean, default=False)
    profile_data = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    role = relationship("Role", back_populates="candidates")
    video_auditions = relationship("VideoAudition", back_populates="candidate", cascade="all, delete-orphan")

class VideoAudition(Base):
    __tablename__ = "video_auditions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    candidate_id = Column(UUID(as_uuid=True), ForeignKey('candidates.id', ondelete='CASCADE'))
    filename = Column(String(255))
    file_path = Column(String(500))
    analysis_results = Column(JSONB)
    overall_score = Column(Numeric(3, 2))
    recommendation = Column(String(50))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    candidate = relationship("Candidate", back_populates="video_auditions")

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey('projects.id', ondelete='CASCADE'))
    report_data = Column(JSONB)
    diversity_metrics = Column(JSONB)
    generated_at = Column(DateTime, default=datetime.utcnow)
    
    project = relationship("Project", back_populates="reports")