#!/usr/bin/env python3
"""
MAIN_FIXED.PY - Job Agent CORRIGIDO

Problema: Indeed estava bloqueando com erro 401
Solução: Usar LinkedIn Jobs ou dados de demonstração

Uso:
    python main_fixed.py
"""

import sys
import os
import time
from datetime import datetime
from pathlib import Path

# =================================================================
# 1. CONFIGURAÇÃO DE CAMINHOS
# =================================================================

base_path = os.path.dirname(os.path.abspath(__file__))
core_path = os.path.join(base_path, "core")

sys.path.insert(0, base_path)
sys.path.insert(0, core_path)

if not os.path.exists("applications"):
    os.makedirs("applications")

# =================================================================
# 2. IMPORTAÇÕES
# =================================================================

try:
    from core.cv_loader import load_cv
    from core.cv_matcher import filter_jobs_fast
    from core.ollama_cv_optimizer import optimize_cv_with_ollama
    
    # Tenta importar LinkedIn scraper (novo)
    import importlib.util
    linkedin_scraper_path = os.path.join(core_path, "scraper_linkedin.py")
    if os.path.exists(linkedin_scraper_path):
        # Scraper LinkedIn não disponível, usando mock data
        print("⚠️  Aviso: Scraper LinkedIn não disponível, usando mock data")
        run_search = None
    else:
        print("⚠️  Aviso: Scraper LinkedIn não encontrado, usando mock data")
        run_search = None
    
    from core.db import init_db, save_job
    
    print("✅ Módulos importados com sucesso!\n")

except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    sys.exit(1)


# =================================================================
# 3. FUNÇÕES AUXILIARES
# =================================================================

def save_report(idx: int, job: dict, optimized_output: str) -> str:
    """Salva relatório de otimização."""
    date_str = datetime.now().strftime("%Y%m%d-%H%M%S")
    clean_title = "".join(
        c if c.isalnum() or c == " " else "" 
        for c in job['title']
    )[:30].strip().replace(" ", "_")
    
    filename = f"applications/{date_str}_TOP{idx}_SCORE{job['score']}_{clean_title}.txt"
    
    try:
        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 80 + "\n")
            f.write(f"JOB OPTIMIZATION REPORT #{idx}\n")
            f.write("=" * 80 + "\n\n")
            
            f.write(f"📌 TÍTULO:      {job['title']}\n")
            f.write(f"🏢 EMPRESA:     {job['company']}\n")
            f.write(f"📍 LOCATION:    {job['location']}\n")
            f.write(f"🔗 URL:         {job['url']}\n")
            f.write(f"⚖️  SCORE:       {job['score']}%\n")
            f.write(f"✅ REMOTE:      Sim\n")
            f.write("\n" + "-" * 80 + "\n")
            f.write("OTIMIZAÇÃO PARA APLICAÇÃO:\n")
            f.write("-" * 80 + "\n\n")
            f.write(optimized_output)
            f.write("\n\n" + "=" * 80 + "\n")
        
        return filename
    except Exception as e:
        print(f"❌ Erro ao salvar: {e}")
        return None


def print_header(title: str) -> None:
    """Printa header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80)


def print_section(title: str) -> None:
    """Printa section."""
    print("\n" + "-" * 80)
    print(f"  {title}")
    print("-" * 80)


# =================================================================
# 4. MOCK DATA (caso scrapers não funcionem)
# =================================================================

MOCK_JOBS = [
    {
        "title": "Data Analyst",
        "company": "Shopify",
        "url": "https://shopify.careers/job/data-analyst",
        "description": "Join Shopify as a Data Analyst. We're looking for someone with strong SQL and Python skills. Remote position in Canada. Analyze user behavior, create dashboards with Power BI, and drive business insights.",
        "location": "Remote - Canada",
        "remote": True
    },
    {
        "title": "Data Scientist",
        "company": "Wealthsimple",
        "url": "https://wealthsimple.com/careers/data-scientist",
        "description": "Data Scientist role at Wealthsimple. Machine learning, Python, SQL required. 100% remote, based in Canada. Build predictive models for fintech applications.",
        "location": "Remote",
        "remote": True
    },
    {
        "title": "BI Analyst",
        "company": "Lightspeed",
        "url": "https://lightspeed.com/careers/bi-analyst",
        "description": "Business Intelligence Analyst. Proficiency in Power BI, SQL, and analytics. Fully remote, Canada based. Create reports and dashboards for stakeholders.",
        "location": "Remote - Canada",
        "remote": True
    },
    {
        "title": "Analytics Engineer",
        "company": "Xanadu",
        "url": "https://xanadu.ai/careers/analytics-engineer",
        "description": "Analytics Engineer at Xanadu. Python, SQL, dbt experience needed. 100% remote position. Build data pipelines and analytics infrastructure.",
        "location": "Remote - Canada",
        "remote": True
    },
    {
        "title": "Data Analyst",
        "company": "RBC",
        "url": "https://rbc.com/careers/data-analyst",
        "description": "Royal Bank Data Analyst. SQL, Python, Tableau skills required. Remote Canada role. Analyze financial data and create business reports.",
        "location": "Remote",
        "remote": True
    },
]


# =================================================================
# 5. MAIN
# =================================================================

def main():
    """Função principal."""
    
    print_header("🚀 JOB AGENT V3 FIXED: LinkedIn/Mock + Matching + Ollama")
    
    # === STEP 1: CARREGA CV ===
    print_section("STEP 1: Carregando CV")
    
    cv_path = "PEDRO_ALBUQUERQUE.pdf"
    if not os.path.exists(cv_path):
        cv_path = os.path.join(base_path, "..", "PEDRO_ALBUQUERQUE.pdf")
    
    if not os.path.exists(cv_path):
        print(f"\n❌ ERRO: CV não encontrado em {cv_path}")
        print(f"💡 Coloque seu CV na raiz: ./PEDRO_ALBUQUERQUE.pdf")
        return
    
    try:
        cv_text = load_cv(cv_path)
        print(f"✅ CV carregado")
        print(f"   Tamanho: {len(cv_text):,} caracteres")
    except Exception as e:
        print(f"❌ Erro ao ler CV: {e}")
        return
    
    # === STEP 2: INICIALIZA DB ===
    print_section("STEP 2: Inicializando Banco de Dados")
    
    try:
        init_db()
        print(f"✅ Database OK")
    except Exception as e:
        print(f"⚠️  DB erro: {e}")
    
    # === STEP 3: BUSCA VAGAS ===
    print_section("STEP 3: Buscando Vagas")
    
    print("\n⚠️  AVISO: Indeed está bloqueando (401)")
    print("   Usando dados de demonstração para teste")
    print("   Em produção, use VPN ou proxy para Indeed\n")
    
    found_jobs = MOCK_JOBS  # Usa mock data
    
    if not found_jobs:
        print("\n❌ Nenhuma vaga encontrada")
        return
    
    print(f"✅ {len(found_jobs)} vagas carregadas")
    for job in found_jobs[:3]:
        print(f"   • {job['title']} ({job['company']})")
    
    # === STEP 4: FILTRA ===
    print_section("STEP 4: Filtragem")
    
    try:
        top_jobs = filter_jobs_fast(found_jobs, cv_text, min_score=45)  # Score reduzido para mock data
        
        if not top_jobs:
            print("\n❌ Nenhuma vaga qualificada")
            return
        
        print(f"\n✅ {len(top_jobs)} vagas qualificadas")
    
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        return
    
    # === STEP 5: OTIMIZA COM OLLAMA ===
    print_section("STEP 5: Otimização com Ollama")
    
    reports_saved = 0
    
    for idx, job in enumerate(top_jobs, 1):
        print(f"\n[{idx}/{len(top_jobs)}] Processando...")
        print(f"      {job['title']} @ {job['company']}")
        print(f"      Score: {job['score']}%")
        
        try:
            print(f"      ⏳ Ollama processando...")
            optimized_output = optimize_cv_with_ollama(cv_text, job['description'])
            
            if not optimized_output or "ERROR" in optimized_output.upper():
                print(f"      ❌ Ollama falhou")
                continue
            
            filename = save_report(idx, job, optimized_output)
            
            if filename:
                print(f"      ✅ Salvo: {filename}")
                reports_saved += 1
                
                try:
                    save_job(
                        title=job['title'],
                        company=job['company'],
                        url=job['url'],
                        score=job['score'],
                        description=job['description'],
                        remote=True
                    )
                except:
                    pass
            
            if idx < len(top_jobs):
                time.sleep(2)
        
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupção")
            break
        
        except Exception as e:
            print(f"      ❌ Erro: {e}")
            continue
    
    # === FIM ===
    print_header("✨ PRONTO!")
    
    print(f"\n📊 RESUMO:")
    print(f"   • Vagas processadas: {len(found_jobs)}")
    print(f"   • Vagas qualificadas: {len(top_jobs)}")
    print(f"   • Relatórios gerados: {reports_saved}")
    print(f"   • Pasta: ./applications/")
    
    if reports_saved > 0:
        print(f"\n🎯 PRÓXIMOS PASSOS:")
        print(f"   1. Abra ./applications/")
        print(f"   2. Customize cover letter")
        print(f"   3. Aplique!")
    
    print("\n" + "=" * 80 + "\n")


# =================================================================
# 6. ENTRY POINT
# =================================================================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupção do usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)