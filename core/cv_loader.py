"""
cv_loader.py - Lê PDF do CV e retorna como string
"""

import PyPDF2
import os


def load_cv(file_path):
    """
    Lê um arquivo PDF e extrai todo o texto.
    
    Args:
        file_path (str): Caminho para o arquivo PDF
        
    Returns:
        str: Texto completo do CV
        
    Raises:
        FileNotFoundError: Se o arquivo não existir
        Exception: Se houver erro ao ler o PDF
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
    
    try:
        with open(file_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            
            for page_num, page in enumerate(reader.pages):
                try:
                    content = page.extract_text()
                    if content:
                        text += content + "\n"
                except Exception as e:
                    print(f"⚠️ Erro ao ler página {page_num}: {e}")
                    continue
            
            if not text.strip():
                raise ValueError("Nenhum texto foi extraído do PDF")
            
            return text
    
    except PyPDF2.PdfReadError as e:
        raise Exception(f"Erro ao ler PDF (pode estar corrompido): {e}")
    except Exception as e:
        raise Exception(f"Erro geral ao processar PDF: {e}")