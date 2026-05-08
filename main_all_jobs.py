#!/usr/bin/env python3
"""
MAIN_ALL_JOBS.PY - Job Agent com score MÍNIMO reduzido

Objetivo: Capturar TODAS as vagas relevantes, mesmo com scores baixos
Permite: Melhorias no CV para aplicar em vagas de "stretch"

Score mínimo: 30% (em vez de 45%)
Processa: TODAS as TOP N vagas (não apenas TOP 3)

Uso:
    python main_all_jobs.py
    python main_all_jobs.py --min-score 25 --top-n 10
"""

import sys
import os
import time
import argparse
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
    from core.db import init_db, save_job, get_top_jobs, export_jobs_csv
    
    # Tenta LinkedIn, depois Indeed, depois mock
    import importlib.util
    linkedin_scraper_spec = importlib.util.find_spec("core.scraper_linkedin")
    if linkedin_scraper_spec is not None:
        try:
            from core.scraper_linkedin import run_search
            print("✅ Usando LinkedIn Jobs scraper")
        except (ImportError, ModuleNotFoundError):
            print("⚠️  Aviso: LinkedIn scraper não pôde ser importado, usando dados de demonstração")
            run_search = None
    else:
        print("⚠️  Aviso: LinkedIn scraper não encontrado, usando dados de demonstração")
        run_search = None
    
    print("✅ Módulos importados com sucesso!\n")

except ImportError as e:
    print(f"❌ Erro de importação: {e}")
    sys.exit(1)


# =================================================================
# 3. MOCK DATA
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
    # Vagas adicionais com scores mais baixos
    {
        "title": "Junior Data Analyst",
        "company": "TD Bank",
        "url": "https://td.com/careers/junior-analyst",
        "description": "Junior Data Analyst position. Learning opportunity with Excel, SQL, Power BI. Remote Canada. Support data analysis for business teams.",
        "location": "Remote - Canada",
        "remote": True
    },
    {
        "title": "Business Analyst",
        "company": "Scotiabank",
        "url": "https://scotiabank.com/careers/ba",
        "description": "Business Analyst with data focus. SQL, Excel, reporting tools. Remote position. Analyze business requirements and data.",
        "location": "Remote",
        "remote": True
    },
    {
        "title": "Data Insights Specialist",
        "company": "Telus",
        "url": "https://telus.com/careers/insights",
        "description": "Data Insights role. Python, SQL, analytics. Remote Canada. Support decision-making with data analysis.",
        "location": "Remote - Canada",
        "remote": True
    },
]


# =================================================================
# 4. FUNÇÕES AUXILIARES
# =================================================================

def save_report(idx: int, job: dict, optimized_output: str) -> str:
    """Salva relatório de otimização."""
    date_str = datetime.now().strftime("%Y%m%d-%H%M%S")
    clean_title = "".join(
        c if c.isalnum() or c == " " else "" 
        for c in job['title']
    )[:30].strip().replace(" ", "_")
    
    filename = f"applications/{date_str}_TOP{idx:02d}_SCORE{job['score']}_{clean_title}.txt"
    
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
# 5. MAIN
# =================================================================

def main(min_score: int = 30, top_n: int = 10, skip_ollama: bool = False):
    """
    Função principal
    
    Args:
        min_score (int): Score mínimo (default 30%)
        top_n (int): Número de vagas a processar (default 10)
        skip_ollama (bool): Pular Ollama? (para teste rápido)
    """
    
    print_header(f"🚀 JOB AGENT: TODAS AS VAGAS (Score >= {min_score}%)")
    
    # === STEP 1: CARREGA CV ===
    print_section("STEP 1: Carregando CV")
    
    cv_path = "PEDRO_ALBUQUERQUE.pdf"
    if not os.path.exists(cv_path):
        cv_path = os.path.join(base_path, "..", "PEDRO_ALBUQUERQUE.pdf")
    
    if not os.path.exists(cv_path):
        print(f"\n❌ CV não encontrado em {cv_path}")
        return
    
    try:
        cv_text = load_cv(cv_path)
        print(f"✅ CV carregado ({len(cv_text):,} caracteres)")
    except Exception as e:
        print(f"❌ Erro: {e}")
        return
    
    # === STEP 2: INICIALIZA DB ===
    print_section("STEP 2: Banco de Dados")
    
    try:
        init_db()
        existing = len(get_top_jobs(limit=1000))
        print(f"✅ Database OK (vagas armazenadas: {existing})")
    except Exception as e:
        print(f"⚠️  Erro: {e}")
    
    # === STEP 3: BUSCA VAGAS ===
    print_section("STEP 3: Buscando Vagas")
    
    print(f"⚠️  Usando dados de demonstração ({len(MOCK_JOBS)} vagas)")
    found_jobs = MOCK_JOBS
    
    print(f"✅ {len(found_jobs)} vagas carregadas")
    
    # === STEP 4: FILTRA COM SCORE BAIXO ===
    print_section(f"STEP 4: Filtragem (Score >= {min_score}%)")
    
    # Filtra com score mínimo BAIXO
    from core.cv_matcher import extract_cv_skills, match_score, is_remote_job
    
    cv_skills = extract_cv_skills(cv_text)
    print(f"\n✅ Skills encontrados: {', '.join(sorted(cv_skills)[:10])}...")
    
    scored_jobs = []
    for job in found_jobs:
        if is_remote_job(job['description']):
            score = match_score(job['description'], cv_skills)
            if score >= min_score:
                job['score'] = score
                scored_jobs.append(job)
    
    # Ordena por score (maior primeiro)
    scored_jobs.sort(key=lambda x: x['score'], reverse=True)
    
    print(f"\n📊 Vagas REMOTE: {len([j for j in found_jobs if is_remote_job(j['description'])])}")
    print(f"📊 Vagas com score >= {min_score}%: {len(scored_jobs)}")
    print(f"🔥 Processando: {min(top_n, len(scored_jobs))} vagas\n")
    
    # Seleciona TOP N
    jobs_to_process = scored_jobs[:top_n]
    
    if not jobs_to_process:
        print("❌ Nenhuma vaga qualificada")
        return
    
    # Mostra lista
    for idx, job in enumerate(jobs_to_process, 1):
        print(f"  [{idx:2d}] {job['title']:<30} @ {job['company']:<20} | Score: {job['score']}%")
    
    # === STEP 5: OTIMIZA ===
    if skip_ollama:
        print_section(f"STEP 5: Pulando Ollama (teste rápido)")
        print("\n⏭️  Saltando otimização Ollama para teste rápido")
        reports_saved = 0
        
        # Apenas salva estrutura básica
        for idx, job in enumerate(jobs_to_process, 1):
            filename = f"applications/{datetime.now().strftime('%Y%m%d-%H%M%S')}_TOP{idx:02d}_SCORE{job['score']}_{job['title'][:20]}.txt"
            try:
                with open(filename, "w") as f:
                    f.write(f"JOB: {job['title']}\n")
                    f.write(f"COMPANY: {job['company']}\n")
                    f.write(f"SCORE: {job['score']}%\n")
                    f.write(f"URL: {job['url']}\n\n")
                    f.write("[SKIP OLLAMA - Teste Rápido]\n")
                reports_saved += 1
            except:
                pass
    else:
        print_section(f"STEP 5: Otimização Ollama (TOP {len(jobs_to_process)})")
        
        reports_saved = 0
        
        for idx, job in enumerate(jobs_to_process, 1):
            print(f"\n[{idx}/{len(jobs_to_process)}] {job['title']} @ {job['company']}")
            print(f"      Score: {job['score']}% | Processando Ollama...")
            
            try:
                optimized_output = optimize_cv_with_ollama(cv_text, job['description'])
                
                if not optimized_output or "ERROR" in optimized_output.upper():
                    print(f"      ❌ Ollama falhou")
                    continue
                
                filename = save_report(idx, job, optimized_output)
                
                if filename:
                    print(f"      ✅ Salvo")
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
                
                if idx < len(jobs_to_process):
                    time.sleep(1)  # Rate limit
            
            except KeyboardInterrupt:
                print("\n⚠️  Interrupção")
                break
            except Exception as e:
                print(f"      ❌ Erro: {e}")
                continue
    
    # === FIM ===
    print_header(f"✨ CONCLUÍDO!")
    
    print(f"\n📊 RESUMO:")
    print(f"   • Vagas encontradas: {len(found_jobs)}")
    print(f"   • Vagas com score >= {min_score}%: {len(scored_jobs)}")
    print(f"   • Vagas processadas: {len(jobs_to_process)}")
    print(f"   • Relatórios gerados: {reports_saved}")
    print(f"   • Pasta: ./applications/")
    
    if reports_saved > 0:
        print(f"\n🎯 PRÓXIMOS PASSOS:")
        print(f"   1. Abra ./applications/")
        print(f"   2. Para vagas HIGH SCORE (80%+):")
        print(f"      → Use o draft cover letter como é")
        print(f"   3. Para vagas MEDIUM/LOW SCORE (30-70%):")
        print(f"      → Customize com melhorias no CV")
        print(f"   4. Aplique!")
    
    # Export para CSV
    print(f"\n💾 Exportando para CSV...")
    try:
        export_jobs_csv("jobs_export.csv")
        print(f"   ✅ jobs_export.csv criado")
    except:
        pass
    
    print("\n" + "=" * 80 + "\n")


# =================================================================
# 6. ENTRY POINT
# =================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Job Agent - Processa TODAS as vagas relevantes"
    )
    parser.add_argument(
        "--min-score",
        type=int,
        default=30,
        help="Score mínimo (default: 30%)"
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=10,
        help="Número de vagas a processar (default: 10)"
    )
    parser.add_argument(
        "--skip-ollama",
        action="store_true",
        help="Pular Ollama (teste rápido)"
    )
    
    args = parser.parse_args()
    
    try:
        main(
            min_score=args.min_score,
            top_n=args.top_n,
            skip_ollama=args.skip_ollama
        )
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupção do usuário")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)