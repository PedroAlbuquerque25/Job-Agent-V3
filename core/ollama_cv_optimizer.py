"""
ollama_cv_optimizer.py - Otimiza CV/Cover Letter usando Ollama local
"""

import requests
import json
from typing import Optional


def ask_ollama(prompt: str, model: str = "llama3.1:latest", timeout: int = 60) -> Optional[str]:
    """
    Faz chamada ao Ollama local.
    
    Args:
        prompt (str): Prompt para o modelo
        model (str): Modelo Ollama (default: llama3.1:latest)
        timeout (int): Timeout em segundos
        
    Returns:
        str: Resposta do modelo ou None se falhar
    """
    try:
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False
            },
            timeout=timeout
        )
        
        if response.status_code == 200:
            data = response.json()
            return data.get("response", "")
        else:
            print(f"❌ Ollama retornou status {response.status_code}")
            return None
    
    except requests.ConnectionError:
        print("❌ ERRO: Ollama não está rodando!")
        print("   Inicie com: ollama serve")
        return None
    except requests.Timeout:
        print(f"⏱️  Timeout ao conectar ao Ollama (limit: {timeout}s)")
        return None
    except Exception as e:
        print(f"❌ Erro ao chamar Ollama: {e}")
        return None


def optimize_cv_with_ollama(cv_text: str, job_description: str) -> str:
    """
    Otimiza CV e cria cover letter para uma vaga específica.
    
    Args:
        cv_text (str): Texto completo do CV
        job_description (str): Descrição da vaga
        
    Returns:
        str: Resposta formatada com otimizações
    """
    
    prompt = f"""Você é um recrutador sênior especializado em Data Science e Analytics no Canadá.

CANDIDATO: Pedro Albuquerque
EXPERIÊNCIA: 3+ anos em operações, analytics e ERP
ESPECIALIZAÇÃO: SQL, Python, Power BI, Análise de dados

=== TAREFA ===
Analise o CV do candidato e a descrição da vaga abaixo.
Forneça:
1. RESUMO PROFISSIONAL OTIMIZADO (2-3 linhas, bold, focado na vaga)
2. SKILLS ALINHADAS (lista as 5 skills mais relevantes para esta vaga)
3. PONTOS FORTES (3 razões concretas por que Pedro é bom para esta vaga)
4. DRAFT COVER LETTER (5-8 linhas, profissional, com gancho específico da vaga)

=== CV DO CANDIDATO ===
{cv_text}

=== DESCRIÇÃO DA VAGA ===
{job_description}

=== FORMATO DE RESPOSTA ===
1. RESUMO PROFISSIONAL
[insira aqui]

2. SKILLS ALINHADAS
- Skill 1: Razão breve
- Skill 2: Razão breve
- Skill 3: Razão breve
- Skill 4: Razão breve
- Skill 5: Razão breve

3. PONTOS FORTES
- Ponto 1: Explicação
- Ponto 2: Explicação
- Ponto 3: Explicação

4. DRAFT COVER LETTER
[insira aqui - profissional, direto, 5-8 linhas]

=== INSTRUÇÕES IMPORTANTES ===
- NÃO trate Pedro como Junior. Ele tem 3+ anos de experiência.
- Foque em resultados quantificáveis se houver no CV.
- Use linguagem profissional mas acessível (canadense, não muito formal).
- Se a vaga é Data Scientist, enfatize machine learning e programação.
- Se a vaga é Data Analyst, enfatize SQL, Power BI, e análise de negócio.
- Se a vaga é BI, enfatize dashboards e storytelling com dados.
- Sempre referencie algo ESPECÍFICO da descrição da vaga.
"""
    
    print(f"   ⏳ Chamando Ollama (timeout: 60s)...")
    response = ask_ollama(prompt, timeout=60)
    
    if response:
        return response
    else:
        return """
❌ ERRO: Ollama não respondeu

Possíveis soluções:
1. Certifique-se que Ollama está rodando: ollama serve
2. Verifique se tem modelo llama3.1 instalado: ollama list
3. Se não tiver, instale: ollama pull llama3.1
4. Aumentar timeout se máquina é lenta
"""


def optimize_cv_with_ollama_lite(cv_text: str, job_description: str) -> str:
    """
    Versão LITE mais rápida (para testes).
    Menos detalhes, mais velocidade.
    
    Args:
        cv_text (str): Texto do CV
        job_description (str): Descrição da vaga
        
    Returns:
        str: Resposta formatada
    """
    
    prompt = f"""Você é um recrutador de Data no Canadá.

Analise o CV e a vaga abaixo. Retorne rapidamente:
1. RESUMO OTIMIZADO (1 linha)
2. TOP 3 SKILLS (direto)
3. COVER LETTER (3 linhas)

CV:
{cv_text[:500]}...

VAGA:
{job_description[:300]}...

Responda APENAS com o formato solicitado, sem explicações extras."""
    
    response = ask_ollama(prompt, timeout=30)
    return response if response else "❌ Ollama offline"