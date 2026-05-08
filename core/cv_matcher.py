"""
cv_matcher.py - Fast matching: skills + remote validation
Sem Ollama no scoring (apenas para otimização)
"""

import re
from typing import List, Set, Dict


SKILLS_HIERARCHY = {
    "core_tech": {
        "weight": 15,
        "items": ["python", "sql", "pandas", "numpy", "scikit-learn", "jupyter", "cte", "joins"]
    },
    "cloud_eng": {
        "weight": 12,
        "items": ["gcp", "google cloud", "bigquery", "aws", "azure", "data pipeline", "etl", "batch processing"]
    },
    "analytics": {
        "weight": 10,
        "items": ["eda", "a/b testing", "feature engineering", "kpi", "hypothesis testing", "storytelling"]
    },
    "tools": {
        "weight": 8,
        "items": ["git", "github", "excel", "power query", "totvs", "protheus", "erp", "wms", "dashboard", "power bi", "tableau"]
    }
}


def extract_cv_skills(cv_text: str) -> Set[str]:
    """
    Extrai skills encontrados no CV baseado na hierarquia.
    
    Args:
        cv_text (str): Texto completo do CV
        
    Returns:
        Set[str]: Skills encontrados
    """
    found = []
    cv_lower = cv_text.lower()
    
    for category in SKILLS_HIERARCHY.values():
        for skill in category["items"]:
            # Busca palavra exata (word boundary)
            pattern = rf'\b{re.escape(skill)}\b'
            if re.search(pattern, cv_lower):
                found.append(skill)
    
    return set(found)


def has_minimum_skills(cv_skills: Set[str]) -> bool:
    """
    Verifica se CV tem SKILLS MÍNIMOS para data roles.
    
    Requerimento: Python + SQL (essencial para qualquer role de data)
    
    Args:
        cv_skills (Set[str]): Skills encontrados no CV
        
    Returns:
        bool: True se tem mínimo necessário
    """
    minimum_required = {"python", "sql"}
    return minimum_required.issubset(cv_skills)


def is_remote_job(job_description: str) -> bool:
    """
    Valida rigorosamente se a vaga é REALMENTE REMOTE.
    
    Critérios:
    - DEVE ter keyword remote
    - NÃO DEVE ter "on-site", "must relocate", etc
    - NÃO DEVE ter cidade específica SEM remote keyword
    
    Args:
        job_description (str): Descrição da vaga
        
    Returns:
        bool: True se é remote
    """
    remote_keywords = [
        "remote", "remoto", "work from home", "wfh",
        "anywhere in canada", "anywhere", "distributed", 
        "async", "fully remote", "100% remote"
    ]
    
    blocking_keywords = [
        "must relocate", "relocation required",
        "on-site", "on site", "in-office", "in office",
        "must be in ", "must be based",
        "hybrid (mostly on-site)", "hybrid with office"
    ]
    
    job_lower = job_description.lower()
    
    # BLOQUEADOR: tem alguma palavra que cancela remote
    if any(bk in job_lower for bk in blocking_keywords):
        return False
    
    # REQUISITO: deve ter remote keyword
    has_remote = any(rk in job_lower for rk in remote_keywords)
    
    return has_remote


def match_score(job_description: str, cv_skills: Set[str]) -> int:
    """
    Calcula score de match rápido (regex only, sem Ollama).
    
    Sistema de pontos:
    - Skill match: até 50 pontos
    - Remote + Canada: até 30 pontos
    - Seniority fit: até 20 pontos
    
    Args:
        job_description (str): Descrição da vaga
        cv_skills (Set[str]): Skills do CV
        
    Returns:
        int: Score 0-100
    """
    score = 0
    job_lower = job_description.lower()
    
    # === 1. SKILL MATCH (50 pontos máximo) ===
    matched_skills = 0
    skill_points = 0
    
    for cat_name, cat_data in SKILLS_HIERARCHY.items():
        for skill in cat_data["items"]:
            if skill in cv_skills:
                # Skill está no CV
                pattern = rf'\b{re.escape(skill)}\b'
                if re.search(pattern, job_lower):
                    # Skill também está na vaga
                    matched_skills += 1
                    weight = cat_data["weight"]
                    skill_points += weight
    
    # Cap skill match em 50
    score += min(skill_points, 50)
    
    # === 2. REMOTE + LOCATION (30 pontos) ===
    if is_remote_job(job_description):
        score += 20  # É realmente remote
    
    if "canada" in job_lower:
        score += 10  # Canada alignment
    
    # === 3. SENIORITY FIT (20 pontos) ===
    # Pedro tem 3+ anos = Pleno/Mid-level
    
    junior_keywords = ["junior", "entry level", "entry-level", "internship", "estágio", "clt", "trainee"]
    pleno_keywords = ["mid-level", "mid level", "pleno", "3+ years", "2-3 years", "2+ years"]
    senior_keywords = ["senior", "lead", "staff", "principal", "5+ years"]
    
    is_junior_job = any(x in job_lower for x in junior_keywords)
    is_pleno_job = any(x in job_lower for x in pleno_keywords)
    is_senior_job = any(x in job_lower for x in senior_keywords)
    
    if is_pleno_job:
        score += 15  # Fit perfeito
    elif not is_junior_job and not is_senior_job:
        score += 10  # Fit ok (genérico)
    elif is_senior_job:
        score += 5   # Stretch goal (você pode crescer)
    # Se é junior e você não quer, não adiciona
    
    # === 4. ROLE TYPE (bônus até 15) ===
    if "data analyst" in job_lower:
        score += 10
    elif "data scientist" in job_lower:
        score += 15
    elif "analytics engineer" in job_lower:
        score += 12
    elif "business intelligence" in job_lower or "bi analyst" in job_lower:
        score += 11
    
    # === 5. CANADIAN COMPANIES (bônus) ===
    canadian_companies = [
        "shopify", "xanadu", "wealthsimple", "lightspeed",
        "canaccord", "torys", "bmo", "rbc", "td bank",
        "scotiabank", "cibc", "brookfield", "bombardier"
    ]
    
    if any(comp in job_lower for comp in canadian_companies):
        score += 5
    
    # Cap em 100
    return min(score, 100)


def filter_jobs_fast(jobs: List[Dict], cv_text: str, min_score: int = 50) -> List[Dict]:
    """
    Filtra vagas rapidamente com 3 critérios:
    1. CV tem skills mínimos?
    2. Vaga é REMOTE?
    3. Score >= threshold?
    
    Retorna TOP 3 vagas ordenadas por score.
    
    Args:
        jobs (List[Dict]): Lista de vagas do scraper
        cv_text (str): Texto do CV
        min_score (int): Score mínimo para incluir (default 50)
        
    Returns:
        List[Dict]: Top 3 vagas qualificadas com score
    """
    print("\n" + "="*70)
    print("FASE 2: FILTRAGEM RÁPIDA (Remote + Skills + Score)")
    print("="*70)
    
    # Extrai skills do CV
    cv_skills = extract_cv_skills(cv_text)
    
    # Valida skill mínimo
    if not has_minimum_skills(cv_skills):
        print("\n❌ FALHA: CV não tem skills mínimos (Python + SQL)")
        print(f"   Skills encontrados: {', '.join(sorted(cv_skills)) if cv_skills else 'Nenhum'}")
        return []
    
    print(f"\n✅ Skills encontrados no CV: {', '.join(sorted(cv_skills))}")
    
    # Filtra jobs
    scored_jobs = []
    
    for job in jobs:
        # 1. Valida REMOTE (filtro duro)
        if not is_remote_job(job['description']):
            continue
        
        # 2. Calcula score
        score = match_score(job['description'], cv_skills)
        
        # 3. Filtra por score mínimo
        if score >= min_score:
            job['score'] = score
            scored_jobs.append(job)
    
    # Ordena por score (maior primeiro)
    scored_jobs.sort(key=lambda x: x['score'], reverse=True)
    
    # Seleciona top 3 (ou menos se não houver 3)
    top_3 = scored_jobs[:3]
    
    print(f"\n📊 Vagas REMOTE: {len([j for j in jobs if is_remote_job(j['description'])])}")
    print(f"📊 Vagas com score >= {min_score}%: {len(scored_jobs)}")
    print(f"🔥 TOP 3 para otimizar com Ollama: {len(top_3)}\n")
    
    if top_3:
        for idx, job in enumerate(top_3, 1):
            print(f"  [{idx}] {job['title'][:50]:<50} | Score: {job['score']:>3}%")
    
    return top_3


# Funções de compatibilidade com código antigo
def match_score_legacy(job_text, cv_skills):
    """Wrapper para compatibilidade com código antigo."""
    return match_score(job_text, cv_skills)