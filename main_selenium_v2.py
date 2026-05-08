#!/usr/bin/env python3
"""
MAIN_SELENIUM_V2.PY - Versão Final Corrigida
"""

import sys
import os
import time
from datetime import datetime

# =================================================================
# 1. CONFIGURAÇÃO DE AMBIENTE
# =================================================================

base_path = os.path.dirname(os.path.abspath(__file__))
core_path = os.path.join(base_path, "core")

# Garante que o Python encontre os módulos locais
sys.path.insert(0, base_path)
sys.path.insert(0, core_path)

if not os.path.exists("applications"):
    os.makedirs("applications")

# =================================================================
# 2. IMPORTAÇÕES
# =================================================================

try:
    from core.cv_loader import load_cv
    from core.cv_matcher import (
        extract_cv_skills, 
        match_score, 
        is_remote_job
    )
    from core.ollama_cv_optimizer import optimize_cv_with_ollama
    from core.db import init_db, save_job
    
    # Importação do seu scraper funcional
    from core.scraper_selenium import run_search
    
    print("✅ Módulos carregados com sucesso!")

except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    sys.exit(1)

# =================================================================
# 3. UTILITÁRIOS
# =================================================================

def save_report(idx: int, job: dict, optimized_output: str) -> str:
    """Gera o arquivo de texto com a análise da IA"""
    date_str = datetime.now().strftime("%Y%m%d-%H%M%S")
    clean_title = "".join(c if c.isalnum() or c == " " else "" for c in job['title'])[:30].strip().replace(" ", "_")
    
    filename = f"applications/{date_str}_TOP{idx:02d}_SCORE{job['score']}_{clean_title}.txt"
    
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write(f"VAGA: {job['title']} | EMPRESA: {job['company']}\n")
            f.write(f"URL: {job['url']}\n")
            f.write(f"SCORE DE ADERÊNCIA: {job['score']}%\n")
            f.write("-" * 50 + "\n")
            f.write(optimized_output)
        return filename
    except Exception as e:
        print(f"❌ Erro ao salvar: {e}")
        return None

# =================================================================
# 4. EXECUÇÃO
# =================================================================

def main():
    print("\n" + "="*50)
    print("🚀 INICIANDO AGENTE DE BUSCA E OTIMIZAÇÃO")
    print("="*50)

    # STEP 1: CV
    cv_path = "PEDRO_ALBUQUERQUE.pdf"
    if not os.path.exists(cv_path):
        print(f"❌ Arquivo {cv_path} não encontrado.")
        return

    cv_text = load_cv(cv_path)
    print(f"✅ Currículo lido: {len(cv_text)} caracteres.")

    # STEP 2: Database
    init_db()

    # STEP 3: Scraper (AQUI ESTÁ A CORREÇÃO DO ERRO)
    print("\n🌐 Chamando Selenium para extrair vagas...")
    # Removido os argumentos query/location para evitar o TypeError
    found_jobs = run_search() 

    if not found_jobs:
        print("⚠️ Nenhuma vaga encontrada pelo Selenium.")
        return

    print(f"✅ Foram encontradas {len(found_jobs)} vagas.")

    # STEP 4: Scoring e Filtro
    cv_skills = extract_cv_skills(cv_text)
    scored_jobs = []

    for job in found_jobs:
        score = match_score(job['description'], cv_skills)
        job['score'] = score
        if score >= 35: # Filtro de qualidade
            scored_jobs.append(job)

    scored_jobs.sort(key=lambda x: x['score'], reverse=True)
    
    # STEP 5: IA / Ollama
    print(f"\n🤖 Processando as {min(len(scored_jobs), 5)} melhores vagas com Ollama...")
    
    for idx, job in enumerate(scored_jobs[:5], 1):
        print(f"  [{idx}] Otimizando para: {job['title']} @ {job['company']} ({job['score']}%)")
        
        try:
            optimized = optimize_cv_with_ollama(cv_text, job['description'])
            if optimized:
                save_report(idx, job, optimized)
                save_job(
                    title=job['title'],
                    company=job['company'],
                    url=job['url'],
                    score=job['score'],
                    description=job['description'],
                    remote=job['remote']
                )
        except Exception as e:
            print(f"    ❌ Erro na IA: {e}")

    print("\n" + "="*50)
    print("✨ PROCESSO CONCLUÍDO! Verifique a pasta /applications")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()