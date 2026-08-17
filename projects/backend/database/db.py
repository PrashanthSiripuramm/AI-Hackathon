import aiosqlite
import os
from backend.config import DATABASE_PATH, ADMIN_USERNAME, ADMIN_PASSWORD
from backend.auth.jwt_auth import get_password_hash

def get_db_path():
    return DATABASE_PATH

async def get_db():
    db = await aiosqlite.connect(get_db_path())
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()

async def init_db():
    async with aiosqlite.connect(get_db_path()) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_id TEXT UNIQUE NOT NULL,
            team_name TEXT NOT NULL,
            track TEXT NOT NULL,
            idea_abstract TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_id TEXT NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            institution TEXT NOT NULL,
            year_of_study TEXT NOT NULL,
            dietary_preference TEXT NOT NULL,
            tshirt_size TEXT NOT NULL,
            age INTEGER NOT NULL,
            is_leader BOOLEAN DEFAULT 0,
            FOREIGN KEY (team_id) REFERENCES teams (team_id) ON DELETE CASCADE
        );
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """)

        # Ensure default admin user exists
        async with db.execute("SELECT * FROM admin_users WHERE username = ?", (ADMIN_USERNAME,)) as cursor:
            admin = await cursor.fetchone()
            if not admin:
                hashed_pw = get_password_hash(ADMIN_PASSWORD)
                await db.execute(
                    "INSERT INTO admin_users (username, password_hash) VALUES (?, ?)",
                    (ADMIN_USERNAME, hashed_pw)
                )
        
        await db.commit()
