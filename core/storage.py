import json
import sqlite3
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

class Storage:
    """Handles data persistence using JSON and SQLite"""
    
    def __init__(self, use_sqlite=False):
        self.app_dir = Path.home() / '.smarttransdoc'
        self.app_dir.mkdir(exist_ok=True)
        
        self.config_file = self.app_dir / 'config.json'
        self.jobs_file = self.app_dir / 'jobs.json'
        self.db_file = self.app_dir / 'database.db'
        
        self.use_sqlite = use_sqlite
        
        if use_sqlite:
            self._init_sqlite()
        else:
            self._init_json()
    
    def _init_json(self):
        """Initialize JSON storage"""
        if not self.config_file.exists():
            self._save_json(self.config_file, {
                'ocr_engine': 'tesseract',
                'translation_service': 'none',
                'openai_api_key': '',
                'deepl_api_key': ''
            })
        
        if not self.jobs_file.exists():
            self._save_json(self.jobs_file, [])
    
    def _init_sqlite(self):
        """Initialize SQLite database"""
        conn = sqlite3.connect(str(self.db_file))
        cursor = conn.cursor()
        
        # Config table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        # Jobs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                filename TEXT,
                status TEXT,
                progress INTEGER,
                source_language TEXT,
                target_language TEXT,
                ocr_engine TEXT,
                translation_service TEXT,
                output_path TEXT,
                error_message TEXT,
                created_at TEXT,
                completed_at TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Initialize default config
        if not self.get_config('ocr_engine'):
            self.save_config({
                'ocr_engine': 'tesseract',
                'translation_service': 'none',
                'openai_api_key': '',
                'deepl_api_key': ''
            })
    
    def _save_json(self, file_path, data):
        """Save data to JSON file"""
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def _load_json(self, file_path):
        """Load data from JSON file"""
        try:
            with open(file_path, 'r') as f:
                return json.load(f)
        except:
            return None
    
    # Config methods
    def get_config(self, key: Optional[str] = None) -> Dict:
        """Get configuration"""
        if self.use_sqlite:
            conn = sqlite3.connect(str(self.db_file))
            cursor = conn.cursor()
            
            if key:
                cursor.execute('SELECT value FROM config WHERE key = ?', (key,))
                result = cursor.fetchone()
                conn.close()
                return result[0] if result else None
            else:
                cursor.execute('SELECT key, value FROM config')
                results = cursor.fetchall()
                conn.close()
                return {row[0]: row[1] for row in results}
        else:
            config = self._load_json(self.config_file)
            if key:
                return config.get(key)
            return config
    
    def save_config(self, config: Dict):
        """Save configuration"""
        if self.use_sqlite:
            conn = sqlite3.connect(str(self.db_file))
            cursor = conn.cursor()
            
            for key, value in config.items():
                cursor.execute(
                    'INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)',
                    (key, str(value))
                )
            
            conn.commit()
            conn.close()
        else:
            current = self._load_json(self.config_file) or {}
            current.update(config)
            self._save_json(self.config_file, current)
    
    # Jobs methods
    def save_job(self, job: Dict):
        """Save job"""
        if self.use_sqlite:
            conn = sqlite3.connect(str(self.db_file))
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO jobs 
                (id, filename, status, progress, source_language, target_language,
                 ocr_engine, translation_service, output_path, error_message,
                 created_at, completed_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                job['id'], job['filename'], job['status'], job['progress'],
                job.get('source_language'), job.get('target_language'),
                job['ocr_engine'], job['translation_service'],
                job.get('output_path'), job.get('error_message'),
                job['created_at'], job.get('completed_at')
            ))
            
            conn.commit()
            conn.close()
        else:
            jobs = self._load_json(self.jobs_file) or []
            
            # Update existing or add new
            found = False
            for i, j in enumerate(jobs):
                if j['id'] == job['id']:
                    jobs[i] = job
                    found = True
                    break
            
            if not found:
                jobs.append(job)
            
            self._save_json(self.jobs_file, jobs)
    
    def get_job(self, job_id: str) -> Optional[Dict]:
        """Get job by ID"""
        if self.use_sqlite:
            conn = sqlite3.connect(str(self.db_file))
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM jobs WHERE id = ?', (job_id,))
            row = cursor.fetchone()
            conn.close()
            
            if row:
                columns = [desc[0] for desc in cursor.description]
                return dict(zip(columns, row))
            return None
        else:
            jobs = self._load_json(self.jobs_file) or []
            for job in jobs:
                if job['id'] == job_id:
                    return job
            return None
    
    def get_all_jobs(self) -> List[Dict]:
        """Get all jobs"""
        if self.use_sqlite:
            conn = sqlite3.connect(str(self.db_file))
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM jobs ORDER BY created_at DESC')
            rows = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            conn.close()
            
            return [dict(zip(columns, row)) for row in rows]
        else:
            jobs = self._load_json(self.jobs_file) or []
            return sorted(jobs, key=lambda x: x['created_at'], reverse=True)
