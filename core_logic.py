# core_logic.py

import os
import hashlib
import shutil
from datetime import datetime
import re
import exifread

def processar_arquivos(pasta_origem, pasta_destino, apenas_duplicatas=False, callback_progresso=None):
    """
    Função principal que executa toda a lógica de organização.
    Recebe um 'callback' para reportar o progresso para a GUI.
    """
    
    def reportar(mensagem):
        if callback_progresso:
            callback_progresso(mensagem)

    # --- PASSO 1: MAPEAMENTO ---
    reportar(f"Mapeando todos os arquivos em '{pasta_origem}'...")
    arquivos_unicos = {}
    duplicatas = []
    
    for pasta_atual, _, nomes_arquivos in os.walk(pasta_origem):
        for nome_arquivo in nomes_arquivos:
            caminho_completo = os.path.join(pasta_atual, nome_arquivo)
            if caminho_completo.endswith('.py'): continue

            file_hash = _calcular_hash(caminho_completo)
            if file_hash:
                if file_hash in arquivos_unicos:
                    duplicatas.append(caminho_completo)
                else:
                    arquivos_unicos[file_hash] = caminho_completo
    
    reportar(f"Encontrados {len(arquivos_unicos)} arquivos únicos e {len(duplicatas)} duplicatas.")

    # --- PASSO 2: EXECUÇÃO ---
    pasta_duplicatas_destino = os.path.join(pasta_destino, "Duplicatas (Quarentena)")
    os.makedirs(pasta_duplicatas_destino, exist_ok=True)

    # Mover duplicatas
    for i, caminho_duplicata in enumerate(duplicatas):
        shutil.move(caminho_duplicata, os.path.join(pasta_duplicatas_destino, os.path.basename(caminho_duplicata)))
        reportar(f"Movendo duplicata {i+1}/{len(duplicatas)}...")
    reportar(f"✓ {len(duplicatas)} duplicatas movidas para '{pasta_duplicatas_destino}'.")

    if apenas_duplicatas:
        reportar("\nOperação 'Apenas Duplicatas' concluída!")
        return

    # Se não for apenas duplicatas, continua para organizar os únicos
    pasta_organizada_destino = os.path.join(pasta_destino, "Fotos Organizadas")
    os.makedirs(pasta_organizada_destino, exist_ok=True)

    for i, (hash_arquivo, caminho_original) in enumerate(arquivos_unicos.items()):
        data_imagem = _obter_data_imagem(caminho_original)
        origem = _obter_origem_simplificada(caminho_original)
        nome_original = os.path.basename(caminho_original)
        
        prefixo_data = data_imagem.strftime('%Y%m%d')
        novo_nome = f"{prefixo_data}_{origem}_{nome_original}"
        
        destino_final = os.path.join(pasta_organizada_destino, novo_nome)
        shutil.move(caminho_original, destino_final)
        reportar(f"Organizando arquivo {i+1}/{len(arquivos_unicos)}: {novo_nome}")

    reportar(f"✓ {len(arquivos_unicos)} arquivos únicos renomeados e organizados.")
    reportar("\n--- ORGANIZAÇÃO CONCLUÍDA! ---")

# Funções auxiliares (prefixadas com _ para indicar uso interno)
def _calcular_hash(caminho_arquivo):
    sha256_hash = hashlib.sha256()
    try:
        with open(caminho_arquivo, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except IOError: return None

def _obter_data_imagem(caminho_arquivo):
    try:
        with open(caminho_arquivo, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="EXIF DateTimeOriginal", details=False)
            if "EXIF DateTimeOriginal" in tags:
                return datetime.strptime(str(tags["EXIF DateTimeOriginal"]), '%Y:%m:%d %H:%M:%S')
    except Exception: pass
    return datetime.fromtimestamp(os.path.getmtime(caminho_arquivo))

def _obter_origem_simplificada(caminho_arquivo):
    nome_arquivo = os.path.basename(caminho_arquivo).lower()
    if "wa" in nome_arquivo or "whatsapp" in nome_arquivo: return "WHATSAPP"
    try:
        with open(caminho_arquivo, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="Image Model", details=False)
            if 'Image Model' in tags:
                modelo = str(tags['Image Model']).strip()
                modelo_limpo = re.sub(r'[^a-zA-Z0-9_-]', '', modelo).upper()
                return modelo_limpo if modelo_limpo else "DISPOSITIVO"
            if 'Image Software' in tags and 'whatsapp' in str(tags['Image Software']).lower(): return "WHATSAPP"
    except Exception: pass
    return "DESCONHECIDO"
