#!/usr/bin/env python3
"""
utils.py - Utilitários para o Job Agent

Funções helper para limpeza, análise, e operações comuns.

Uso:
    python utils.py clean-db
    python utils.py export-csv
    python utils.py stats
"""

import sys
import os
from pathlib import Path
from datetime import datetime


def clean_applications_folder(days: int = 7) -> None:
    """
    Remove relatórios mais antigos que N dias.
    
    Args:
        days (int): Dias (default 7)
    """
    app_folder = Path("applications")
    
    if not app_folder.exists():
        print("ℹ️  Pasta applications/ não existe")
        return
    
    cutoff = datetime.now().timestamp() - (days * 86400)
    deleted = 0
    
    for file in app_folder.glob("*.txt"):
        if file.stat().st_mtime < cutoff:
            file.unlink()
            deleted += 1
            print(f"🗑️  Deletado: {file.name}")
    
    print(f"\n✅ {deleted} arquivos antigos deletados")


def export_jobs_to_csv(filename: str = "jobs_export.csv") -> None:
    """
    Exporta vagas do banco para CSV.
    
    Args:
        filename (str): Nome do arquivo
    """
    try:
        from core.db import export_jobs_csv
        
        success = export_jobs_csv(filename)
        if success:
            print(f"✅ Vagas exportadas para {filename}")
    
    except Exception as e:
        print(f"❌ Erro ao exportar: {e}")


def show_stats() -> None:
    """Mostra estatísticas do banco de dados."""
    try:
        from core.db import get_job_count, get_top_jobs
        
        print("\n" + "="*70)
        print("  ESTATÍSTICAS DO BANCO DE DADOS")
        print("="*70)
        
        total = get_job_count(remote_only=False)
        remote = get_job_count(remote_only=True)
        
        print(f"\n  Total de vagas: {total}")
        print(f"  Vagas REMOTE: {remote}")
        print(f"  Vagas presenciais: {total - remote}")
        
        top_jobs = get_top_jobs(limit=5)
        
        if top_jobs:
            print(f"\n  TOP 5 VAGAS (por score):")
            print(f"  {'-'*68}")
            for idx, (title, company, url, score) in enumerate(top_jobs, 1):
                print(f"  {idx}. {title[:45]:<45} | Score: {score}%")
        
        print("\n" + "="*70 + "\n")
    
    except Exception as e:
        print(f"❌ Erro ao buscar stats: {e}")


def clean_db() -> None:
    """Limpa vagas antigas do banco (> 30 dias)."""
    try:
        from core.db import clear_old_jobs
        
        deleted = clear_old_jobs(days=30)
        print(f"✅ {deleted} vagas antigas (> 30 dias) deletadas")
    
    except Exception as e:
        print(f"❌ Erro ao limpar DB: {e}")


def reset_db() -> None:
    """CUIDADO: Deleta o banco inteiro."""
    try:
        db_file = Path("jobs.db")
        
        if db_file.exists():
            confirm = input("⚠️  Tem certeza? Isso vai deletar ALL vagas? (sim/não): ")
            
            if confirm.lower() == "sim":
                db_file.unlink()
                
                # Recria banco vazio
                from core.db import init_db
                init_db()
                
                print("✅ Banco resetado")
            else:
                print("❌ Cancelado")
    
    except Exception as e:
        print(f"❌ Erro: {e}")


def show_recent_applications(limit: int = 5) -> None:
    """Mostra relatórios mais recentes."""
    try:
        app_folder = Path("applications")
        
        if not app_folder.exists():
            print("ℹ️  Pasta applications/ não existe ainda")
            return
        
        files = sorted(
            app_folder.glob("*.txt"),
            key=lambda x: x.stat().st_mtime,
            reverse=True
        )[:limit]
        
        print("\n" + "="*70)
        print(f"  ÚLTIMOS {len(files)} RELATÓRIOS")
        print("="*70)
        
        for idx, file in enumerate(files, 1):
            size = file.stat().st_size
            mtime = datetime.fromtimestamp(file.stat().st_mtime)
            
            print(f"\n  {idx}. {file.name}")
            print(f"     Data: {mtime.strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"     Tamanho: {size:,} bytes")
        
        print("\n" + "="*70 + "\n")
    
    except Exception as e:
        print(f"❌ Erro: {e}")


def main():
    """Entry point."""
    if len(sys.argv) < 2:
        print("""
╔════════════════════════════════════════════════════════════════════╗
║              JOB AGENT - UTILITÁRIOS                               ║
╚════════════════════════════════════════════════════════════════════╝

Uso:
    python utils.py <comando>

Comandos:
    clean-reports    Remove relatórios antigos (> 7 dias)
    clean-db         Remove vagas antigas do banco (> 30 dias)
    reset-db         ⚠️  DELETA o banco inteiro (CUIDADO!)
    export-csv       Exporta vagas para jobs_export.csv
    stats            Mostra estatísticas do banco
    recent           Mostra últimos 5 relatórios

Exemplos:
    python utils.py stats
    python utils.py clean-reports
    python utils.py export-csv
""")
        return
    
    command = sys.argv[1].lower()
    
    if command == "clean-reports":
        print("🗑️  Limpando relatórios antigos...")
        clean_applications_folder(days=7)
    
    elif command == "clean-db":
        print("🗑️  Limpando banco...")
        clean_db()
    
    elif command == "reset-db":
        print("⚠️  RESET DE BANCO")
        reset_db()
    
    elif command == "export-csv":
        print("📊 Exportando para CSV...")
        export_jobs_to_csv()
    
    elif command == "stats":
        show_stats()
    
    elif command == "recent":
        show_recent_applications()
    
    else:
        print(f"❌ Comando desconhecido: {command}")
        print("   Use: python utils.py (sem argumentos) para ver opções")


if __name__ == "__main__":
    main()