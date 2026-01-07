"""
Database connection and utilities for SQLite.
"""
import sqlite3
import logging
import os
from contextlib import contextmanager
from typing import Optional

logger = logging.getLogger(__name__)


class Database:
    """SQLite database connection manager."""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn: Optional[sqlite3.Connection] = None
        
    def connect(self):
        """Create database connection."""
        # Ensure output directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        logger.info(f"Connected to database: {self.db_path}")
        
    def close(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")
            
    def execute_script(self, script_path: str):
        """Execute SQL script from file."""
        with open(script_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        self.conn.executescript(schema_sql)
        self.conn.commit()
        logger.info(f"Executed schema script: {script_path}")
        
    def execute(self, sql: str, params: tuple = ()):
        """Execute SQL statement."""
        cursor = self.conn.execute(sql, params)
        self.conn.commit()
        return cursor
        
    def executemany(self, sql: str, params_list: list):
        """Execute SQL statement with multiple parameter sets."""
        cursor = self.conn.executemany(sql, params_list)
        self.conn.commit()
        return cursor
        
    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        try:
            yield self
            self.conn.commit()
        except Exception as e:
            self.conn.rollback()
            logger.error(f"Transaction rolled back: {e}")
            raise
            
    def get_count(self, table: str) -> int:
        """Get row count for a table."""
        cursor = self.conn.execute(f"SELECT COUNT(*) FROM {table}")
        return cursor.fetchone()[0]

