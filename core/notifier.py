"""
notifier.py - Notificações via Telegram
Opcional: se não configurar, apenas printa no console
"""

import os
import requests
from typing import Optional
from dotenv import load_dotenv


load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TELEGRAM_ENABLED = bool(TELEGRAM_TOKEN and TELEGRAM_CHAT_ID)


def send_notification(message: str) -> bool:
    """
    Envia notificação via Telegram.
    Se não configurado, apenas printa.
    
    Args:
        message (str): Mensagem a enviar
        
    Returns:
        bool: True se sucesso
    """
    if not TELEGRAM_ENABLED:
        print(f"📢 [Notificação local] {message}")
        return False
    
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        
        response = requests.post(
            url,
            json={
                "chat_id": TELEGRAM_CHAT_ID,
                "text": message,
                "parse_mode": "Markdown"
            },
            timeout=5
        )
        
        if response.status_code == 200:
            return True
        else:
            print(f"⚠️  Telegram retornou {response.status_code}")
            return False
    
    except Exception as e:
        print(f"⚠️  Erro ao enviar Telegram: {e}")
        return False


def notify_top_job(job_title: str, company: str, score: int, url: str) -> None:
    """
    Notifica quando encontra uma vaga TOP (score >= 75%).
    
    Args:
        job_title (str): Título da vaga
        company (str): Empresa
        score (int): Score de match
        url (str): URL da vaga
    """
    message = f"""🔥 **TOP JOB FOUND!**
    
Título: {job_title}
Empresa: {company}
Score: {score}%
URL: {url}
"""
    
    send_notification(message)


def notify_batch_complete(total_jobs: int, top_3: int) -> None:
    """
    Notifica quando batch de busca foi completado.
    
    Args:
        total_jobs (int): Total de vagas encontradas
        top_3 (int): Quantas chegaram ao top 3
    """
    message = f"""✨ **Job Search Complete**
    
Total encontrado: {total_jobs}
Qualificadas: {top_3}

Verifique os relatórios em ./applications/
"""
    
    send_notification(message)


if __name__ == "__main__":
    # Test
    if TELEGRAM_ENABLED:
        print("✅ Telegram configurado")
        send_notification("Test message from Job Agent")
    else:
        print("ℹ️  Telegram não configurado (use .env)")