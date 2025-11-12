#!/usr/bin/env python3
"""
Initialize the Talent Casting Agent database
Creates PostgreSQL tables and ChromaDB collections
"""

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add current directory to path for imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import connection
from connection import engine, Base, init_database
import models
from models import Project, Script, Role, Candidate, VideoAudition, Report
import chroma_client as chroma_module
from chroma_client import chroma_client

def create_database_if_not_exists():
    """Create the casting_db database if it doesn't exist"""
    # Get database credentials from environment
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = int(os.getenv("DB_PORT", "5432"))
    db_user = os.getenv("DB_USER", "postgres")
    db_password = os.getenv("DB_PASSWORD", "postgres")
    db_name = os.getenv("DB_NAME", "casting_db")
    
    try:
        # Connect to default postgres database
        conn = psycopg2.connect(
            host=db_host,
            port=db_port,
            user=db_user,
            password=db_password,
            database="postgres"
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname='{db_name}'")
        exists = cursor.fetchone()
        
        if not exists:
            cursor.execute(f"CREATE DATABASE {db_name}")
            print(f"✅ Created database: {db_name}")
        else:
            print(f"ℹ️  Database {db_name} already exists")
        
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        raise

def create_data_directories():
    """Create necessary data directories"""
    directories = [
        "data/chroma_db",
        "data/talent_profiles",
        "data/scripts",
        "data/auditions",
        "data/reports"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

def initialize_chromadb():
    """Initialize ChromaDB collection"""
    try:
        collection = chroma_client.get_or_create_talent_collection()
        count = collection.count()
        print(f"✅ ChromaDB initialized. Talent profiles: {count}")
    except Exception as e:
        print(f"❌ Error initializing ChromaDB: {e}")
        raise

def main():
    """Main initialization function"""
    print("🚀 Starting Talent Casting Agent Database Setup...\n")
    
    # Step 1: Create database
    print("Step 1: Creating PostgreSQL database...")
    create_database_if_not_exists()
    
    # Step 2: Create tables
    print("\nStep 2: Creating database tables...")
    init_database()
    
    # Step 3: Create data directories
    print("\nStep 3: Creating data directories...")
    create_data_directories()
    
    # Step 4: Initialize ChromaDB
    print("\nStep 4: Initializing ChromaDB...")
    initialize_chromadb()
    
    print("\n✨ Database setup complete!")
    print("\n📊 Summary:")
    print("  - PostgreSQL database: casting_db")
    print("  - Tables: projects, scripts, roles, candidates, video_auditions, reports")
    print("  - ChromaDB collection: talent_profiles")
    print("  - Data directories created in ./data/")
    print("\n🎯 Next steps:")
    print("  1. Run: python utils/generate_sample_data.py")
    print("  2. Start building the agent!")

if __name__ == "__main__":
    main()