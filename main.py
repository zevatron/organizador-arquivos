# -*- coding: utf-8 -*-

import os
import hashlib
import shutil
from datetime import datetime
import re
import exifread

# --- CONFIGURAÇÕES ---
PASTA_ORIGEM = "ImagensParaOrganizar"
PASTA_DESTINO_FINAL = "Fotos Organizadas"
PASTA_DUPLICATAS = "Duplicatas (Quarentena)"
# --- FIM DAS CONFIGURAÇÕES ---

def calcular_hash(caminho_arquivo):
    sha256_hash = hashlib.sha256()
    try:
        with open(caminho_arquivo, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except IOError:
        print(f"Erro ao ler o arquivo: {caminho_arquivo}")
        return None

def obter_data_imagem(caminho_arquivo):
    try:
        with open(caminho_arquivo, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="EXIF DateTimeOriginal", details=False)
            if "EXIF DateTimeOriginal" in tags:
                return datetime.strptime(str(tags["EXIF DateTimeOriginal"]), '%Y:%m:%d %H:%M:%S')
    except Exception: pass
    return datetime.fromtimestamp(os.path.getmtime(caminho_arquivo))

def obter_origem_simplificada(caminho_arquivo):
    nome_arquivo = os.path.basename(caminho_arquivo).lower()
    if "wa" in nome_arquivo or "whatsapp" in nome_arquivo:
        return "WHATSAPP"
    try:
        with open(caminho_arquivo, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="Image Model", details=False)
            if 'Image Model' in tags:
                modelo = str(tags['Image Model']).strip()
                modelo_limpo = re.sub(r'[^a-zA-Z0-9_-]', '', modelo).upper()
                return modelo_limpo if modelo_limpo else "DISPOSITIVO"
            if 'Image Software' in tags and 'whatsapp' in str(tags['Image Software']).lower():
                return "WHATSAPP"
    except Exception: pass
    return "DESCONHECIDO"

def main():
    print("--- Assistente de Organização (v6 - Navega em Subpastas) ---")

    if not os.path.isdir(PASTA_ORIGEM):
        print(f"\nERRO: A pasta de origem '{PASTA_ORIGEM}' não foi encontrada.")
        input("Pressione Enter para sair."); return

    # 1. Mapear arquivos e encontrar duplicatas (AGORA NAVEGANDO EM SUBPASTAS)
    print("\n[PASSO 1/3] Mapeando todos os arquivos (incluindo subpastas) e procurando duplicatas...")
    arquivos_unicos = {}
    duplicatas_para_mover = []
    
    # *** AQUI ESTÁ A MUDANÇA PRINCIPAL: USANDO OS.WALK() ***
    for pasta_atual, subpastas, nomes_arquivos in os.walk(PASTA_ORIGEM):
        for nome_arquivo in nomes_arquivos:
            caminho_completo = os.path.join(pasta_atual, nome_arquivo)
            
            # Ignora o próprio script se ele estiver na pasta de origem
            if caminho_completo.endswith('.py'):
                continue

            file_hash = calcular_hash(caminho_completo)
            if file_hash:
                if file_hash in arquivos_unicos:
                    duplicatas_para_mover.append(caminho_completo)
                else:
                    arquivos_unicos[file_hash] = caminho_completo
    
    print(f"Encontrados {len(arquivos_unicos)} arquivos únicos e {len(duplicatas_para_mover)} duplicatas em toda a estrutura de pastas.")

    # 2. Planejar a renomeação
    print("\n[PASSO 2/3] Planejando a renomeação dos arquivos...")
    plano_de_movimentacao = []
    if arquivos_unicos:
        for hash_arquivo, caminho_original in arquivos_unicos.items():
            data_imagem = obter_data_imagem(caminho_original)
            origem = obter_origem_simplificada(caminho_original)
            nome_original = os.path.basename(caminho_original)
            
            prefixo_data = data_imagem.strftime('%Y%m%d')
            novo_nome = f"{prefixo_data}_{origem}_{nome_original}"
            
            plano_de_movimentacao.append({
                "de": caminho_original,
                "para": os.path.join(PASTA_DESTINO_FINAL, novo_nome)
            })

    # 3. Relatório e Confirmação
    print("\n--- RELATÓRIO DE AÇÕES ---")
    print(f"Serão movidas {len(duplicatas_para_mover)} duplicatas para a pasta '{PASTA_DUPLICATAS}'.")
    print(f"Serão RENOMEADOS e movidos {len(plano_de_movimentacao)} arquivos únicos para a pasta '{PASTA_DESTINO_FINAL}'.")
    if plano_de_movimentacao:
        # Pega o nome do arquivo do plano para o exemplo
        exemplo_nome_arquivo = os.path.basename(plano_de_movimentacao[0]['para'])
        print(f"Exemplo de novo nome: '{exemplo_nome_arquivo}'")
    print("\nNENHUMA ALTERAÇÃO FOI FEITA AINDA.")

    try:
        confirmacao = input("\nVocê aprova a execução deste plano? (s/n): ").lower()
        if confirmacao != 's':
            print("\nOperação cancelada."); return
    except KeyboardInterrupt:
        print("\nOperação cancelada."); return

    # 4. Execução
    print("\n[PASSO 3/3] Executando o plano de organização...")
    os.makedirs(PASTA_DESTINO_FINAL, exist_ok=True)
    os.makedirs(PASTA_DUPLICATAS, exist_ok=True)

    for caminho_duplicata in duplicatas_para_mover:
        try:
            shutil.move(caminho_duplicata, os.path.join(PASTA_DUPLICATAS, os.path.basename(caminho_duplicata)))
        except FileNotFoundError:
            # Isso pode acontecer se uma duplicata estava em uma pasta que foi movida/removida
            print(f"Aviso: Não foi possível mover a duplicata '{caminho_duplicata}', talvez já tenha sido processada.")
    print(f"✓ {len(duplicatas_para_mover)} duplicatas processadas.")

    for item in plano_de_movimentacao:
        try:
            shutil.move(item["de"], item["para"])
        except FileNotFoundError:
            print(f"Aviso: Não foi possível mover '{item['de']}', talvez já tenha sido processado como parte de uma duplicata.")
    print(f"✓ {len(plano_de_movimentacao)} arquivos únicos renomeados e organizados.")

    print("\n--- ORGANIZAÇÃO CONCLUÍDA! ---")
    print("Dica: As pastas vazias que sobraram em 'ImagensParaOrganizar' podem ser apagadas manualmente.")
    input("Pressione Enter para sair.")

if __name__ == "__main__":
    main()
