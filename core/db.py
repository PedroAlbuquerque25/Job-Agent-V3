"""
db.py - Persistência de vagas em SQLite
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Tuple, Optional


# Caminho do DB (uma pasta acima de /core)
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "jobs.db")


def init_db() -> bool:
    """
    Inicializa banco de dados e cria tabela se não existir.
    
    Returns:
        bool: True se sucesso, False se erro
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            company TEXT NOT NULL,
            url TEXT UNIQUE NOT NULL,
            score INTEGER,
            description TEXT,
            remote INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)
        
        # Index para queries mais rápidas
        c.execute("""
        CREATE INDEX IF NOT EXISTS idx_score ON jobs(score DESC)
        """)
        
        c.execute("""
        CREATE INDEX IF NOT EXISTS idx_remote ON jobs(remote)
        """)
        
        conn.commit()
        conn.close()
        
        print(f"💾 Banco de dados OK: {DB_PATH}")
        return True
    
    except Exception as e:
        print(f"❌ Erro ao inicializar DB: {e}")
        return False


def save_job(
    title: str,
    company: str,
    url: str,
    score: int = 0,
    description: str = "",
    remote: bool = True
) -> bool:
    """
    Salva uma vaga no banco.
    Se URL já existe, ignora (evita duplicatas).
    
    Args:
        title (str): Título da vaga
        company (str): Empresa
        url (str): URL da vaga
        score (int): Score de match (0-100)
        description (str): Descrição da vaga
        remote (bool): É remote?
        
    Returns:
        bool: True se foi inserida, False se duplicada ou erro
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute("""
        INSERT OR IGNORE INTO jobs (title, company, url, score, description, remote)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (title, company, url, score, description, 1 if remote else 0))
        
        conn.commit()
        success = c.rowcount > 0
        conn.close()
        
        return success
    
    except Exception as e:
        print(f"❌ Erro ao salvar vaga: {e}")
        return False


def get_top_jobs(limit: int = 10, remote_only: bool = True) -> List[Tuple]:
    """
    Retorna as melhores vagas ordenadas por score.
    
    Args:
        limit (int): Limite de vagas
        remote_only (bool): Apenas remote?
        
    Returns:
        List[Tuple]: Lista de (title, company, url, score)
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        query = "SELECT title, company, url, score FROM jobs"
        params = []
        
        if remote_only:
            query += " WHERE remote = 1"
        
        query += " ORDER BY score DESC LIMIT ?"
        params.append(limit)
        
        c.execute(query, params)
        rows = c.fetchall()
        conn.close()
        
        return rows
    
    except Exception as e:
        print(f"❌ Erro ao buscar vagas: {e}")
        return []


def get_job_count(remote_only: bool = True) -> int:
    """
    Retorna total de vagas no banco.
    
    Args:
        remote_only (bool): Contar apenas remote?
        
    Returns:
        int: Número de vagas
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        if remote_only:
            c.execute("SELECT COUNT(*) FROM jobs WHERE remote = 1")
        else:
            c.execute("SELECT COUNT(*) FROM jobs")
        
        count = c.fetchone()[0]
        conn.close()
        
        return count
    
    except Exception as e:
        print(f"❌ Erro ao contar vagas: {e}")
        return 0


def clear_old_jobs(days: int = 30) -> int:
    """
    Remove vagas mais antigas que N dias.
    
    Args:
        days (int): Dias (default 30)
        
    Returns:
        int: Número de vagas deletadas
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        c.execute("""
        DELETE FROM jobs 
        WHERE created_at < datetime('now', '-' || ? || ' days')
        """, (days,))
        
        deleted = c.rowcount
        conn.commit()
        conn.close()
        
        return deleted
    
    except Exception as e:
        print(f"❌ Erro ao limpar DB: {e}")
        return 0


def export_jobs_csv(filename: str = "jobs_export.csv") -> bool:
    """
    Exporta vagas para CSV.
    
    Args:
        filename (str): Nome do arquivo
        
    Returns:
        bool: True se sucesso
    """
    try:
        import csv
        
        jobs = get_top_jobs(limit=1000, remote_only=False)
        
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["Title", "Company", "URL", "Score"])
            writer.writerows(jobs)
        
        print(f"✅ {len(jobs)} vagas exportadas para {filename}")
        return True
    
    except Exception as e:
        print(f"❌ Erro ao exportar CSV: {e}")
        return False


if __name__ == "__main__":
    # Test
    init_db()
    count = get_job_count()
    print(f"Total de vagas no banco: {count}")
    
    top = get_top_jobs(5)
    if top:
        print("\nTop 5 vagas:")
        for job in top:
            print(f"  {job[0]} - {job[1]} (Score: {job[3]}%)")