"""
==============================================================================
Projeto data major — Tópicos de Banco de Dados (IESB 2026)
Responsável: Extract (Coleta Automatizada)
Professor: Rodrigo Gonçalves
==============================================================================
"""

import os
import sys
import hashlib
import requests
import urllib3
from pathlib import Path
from datetime import datetime

# Desativa os avisos de segurança no console por causa do 'verify=False'
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# =============================================================================
# CONFIGURAÇÕES GERAIS
# =============================================================================

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
TIMEOUT = 300  # 5 minutos (arquivos do INEP são pesados)
CHUNK_SIZE = 1024 * 1024  # 1 MB por bloco

# =============================================================================
# CATÁLOGO DE DATASETS (Fontes Oficiais INEP)
# =============================================================================

DATASETS = [
    {
        "nome": "ANA 2014",
        "url": "https://download.inep.gov.br/microdados/microdados_ana_2014.zip",
        "destino": "ana/ana_2014.zip",
    },
    {
        "nome": "ANA 2016",
        "url": "https://download.inep.gov.br/microdados/microdados_ana_2016.zip",
        "destino": "ana/ana_2016.zip",
    },
    {
        "nome": "Censo Escolar 2014",
        "url": "https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2014.zip",
        "destino": "censo/censo_escolar_2014.zip",
    },
    {
        "nome": "Censo Escolar 2016",
        "url": "https://download.inep.gov.br/dados_abertos/microdados_censo_escolar_2016.zip",
        "destino": "censo/censo_escolar_2016.zip",
    },
    {
        "nome": "INSE 2013",
        "url": "https://download.inep.gov.br/informacoes_estatisticas/indicadores_educacionais/2011_2013/nivel_socioeconomico/Indicador_INSE_por_Escola.zip",
        "destino": "inse/inse_2013.zip",
    },
    {
        "nome": "INSE 2015",
        "url": "https://download.inep.gov.br/informacoes_estatisticas/indicadores_educacionais/2015/nivel_socioeconomico/Indicador_Inse_2015.zip",
        "destino": "inse/inse_2015.zip",
    },
]

# =============================================================================
# FUNÇÕES DE SUPORTE
# =============================================================================

def criar_diretorios():
    """Cria a estrutura de pastas raw necessária para o projeto[cite: 37]."""
    for subdir in ["ana", "censo", "inse"]:
        (RAW_DIR / subdir).mkdir(parents=True, exist_ok=True)
    print(f"[OK] Estrutura raw criada em: {RAW_DIR}\n")

def calcular_md5(filepath: Path) -> str:
    """Garante a integridade técnica do arquivo baixado."""
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            md5.update(chunk)
    return md5.hexdigest()

def formatar_tamanho(bytes_: int) -> str:
    for unidade in ["B", "KB", "MB", "GB"]:
        if bytes_ < 1024: return f"{bytes_:.1f} {unidade}"
        bytes_ /= 1024
    return f"{bytes_:.1f} TB"

# =============================================================================
# LÓGICA DE EXTRAÇÃO
# =============================================================================

def baixar_arquivo(dataset: dict) -> bool:
    url = dataset["url"]
    destino = RAW_DIR / dataset["destino"]
    nome = dataset["nome"]

    # Headers simulando navegador real (User-Agent)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Referer": "https://www.gov.br/inep/pt-br/acesso-a-informacao/dados-abertos/microdados"
    }

    print(f"{'='*65}\n Iniciando: {nome}")

    if destino.exists():
        print(f" [SKIP] Arquivo já presente: {formatar_tamanho(destino.stat().st_size)}")
        return True

    try:
        # verify=False ignora o erro de certificado SSL do servidor do INEP
        response = requests.get(url, stream=True, timeout=TIMEOUT, headers=headers, verify=False)
        response.raise_for_status()

        tamanho_total = int(response.headers.get("content-length", 0))
        baixado = 0

        with open(destino, "wb") as f:
            for chunk in response.iter_content(chunk_size=CHUNK_SIZE):
                if chunk:
                    f.write(chunk)
                    baixado += len(chunk)
                    if tamanho_total > 0:
                        progresso = (baixado / tamanho_total) * 100
                        print(f" ... Progresso: {progresso:.1f}% ({formatar_tamanho(baixado)})", end="\r")

        print(f"\n [OK] Finalizado | MD5: {calcular_md5(destino)}")
        return True

    except Exception as e:
        print(f"\n [ERRO] Falha crítica em {nome}: {e}")
        if destino.exists(): destino.unlink() # Remove lixo se o download falhar
        return False

# =============================================================================
# MAIN
# =============================================================================

def main():
    print("PROJETO DATA MAJOR - PIPELINE DE EXTRAÇÃO [cite: 61, 63]")
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n")
    
    criar_diretorios()
    sucessos = 0

    for ds in DATASETS:
        if baixar_arquivo(ds):
            sucessos += 1
        print()

    print("="*65)
    print(f" RESUMO: {sucessos}/{len(DATASETS)} arquivos baixados com sucesso.")
    print("="*65)
    
    # Lembrete de volume de dados [cite: 55]
    print("\nAVISO TÉCNICO: Os arquivos brutos são volumosos.")
    print("O Responsável pelo Transform deve filtrar os dados para o limite de 30MB-60MB[cite: 55].")

if __name__ == "__main__":
    main()