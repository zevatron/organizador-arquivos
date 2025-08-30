# -*- coding: utf-8 -*-

import os
import hashlib
import shutil
from datetime import datetime
import json
import exifread

# --- CONFIGURAÇÕES ---
ARQUIVO_CONFIG_DISPOSITIVOS = "config_dispositivos.json"

# Nomes dos prefixos e pastas
PREFIXOS = {
    "pessoal": "[PESSOAL]",
    "terceiros": "[TERCEIROS]",
    "whatsapp": "[WHATSAPP]",
    "desconhecido": "[DESCONHECIDO]"
}
PASTAS = {
    "pessoal": "Pessoais",
    "terceiros": os.path.join("Recebidas", "Fotos de Terceiros"),
    "whatsapp": os.path.join("Recebidas", "WhatsApp"),
    "desconhecido": os.path.join("Recebidas", "Outras Recebidas"),
    "promover": "✨ PROMOVER ✨",
    "duplicatas": "Duplicatas (Quarentena)"
}
# --- FIM DAS CONFIGURAÇÕES ---

def carregar_config_dispositivos():
    """Carrega as classificações de dispositivos de um arquivo JSON."""
    if os.path.exists(ARQUIVO_CONFIG_DISPOSITIVOS):
        with open(ARQUIVO_CONFIG_DISPOSITIVOS, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def salvar_config_dispositivos(config):
    """Salva as classificações de dispositivos em um arquivo JSON."""
    with open(ARQUIVO_CONFIG_DISPOSITIVOS, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=4)

def calcular_hash(caminho_arquivo):
    sha256_hash = hashlib.sha256()
    try:
        with open(caminho_arquivo, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except IOError: return None

def obter_data_imagem(caminho_arquivo):
    try:
        with open(caminho_arquivo, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="EXIF DateTimeOriginal", details=False)
            if "EXIF DateTimeOriginal" in tags:
                return datetime.strptime(str(tags["EXIF DateTimeOriginal"]), '%Y:%m:%d %H:%M:%S')
    except Exception: pass
    return datetime.fromtimestamp(os.path.getmtime(caminho_arquivo))

def extrair_info_dispositivo(caminho_arquivo):
    """Extrai a string 'fabricante modelo' ou 'whatsapp' dos metadados."""
    nome_arquivo = os.path.basename(caminho_arquivo).lower()
    if "wa" in nome_arquivo or "whatsapp" in nome_arquivo:
        return "whatsapp"
    try:
        with open(caminho_arquivo, 'rb') as f:
            tags = exifread.process_file(f, stop_tag="Image Model", details=False)
            if 'Image Make' in tags and 'Image Model' in tags:
                fabricante = str(tags['Image Make']).strip().lower()
                modelo = str(tags['Image Model']).strip().lower()
                return f"{fabricante} {modelo}"
            if 'Image Software' in tags and 'whatsapp' in str(tags['Image Software']).lower():
                return "whatsapp"
    except Exception: pass
    return None # Retorna None se não encontrar nada

def main():
    print("--- Assistente de Organização de Imagens (Fase 1 - v4 com Descoberta) ---")

    PASTA_ORIGEM = input('Qual a pasta a ser analisada?')

    if not os.path.isdir(PASTA_ORIGEM):
        print(f"\nERRO: A pasta de origem '{PASTA_ORIGEM}' não foi encontrada.")
        input("Pressione Enter para sair."); return

    # 1. Mapeamento de arquivos e extração de origens
    print("\n[PASSO 1/4] Mapeando arquivos e descobrindo origens...")
    arquivos_por_hash = {}
    duplicatas = []
    origens_descobertas = set()

    with os.scandir(PASTA_ORIGEM) as it:
        for entry in it:
            if entry.is_file():
                file_hash = calcular_hash(entry.path)
                if file_hash:
                    if file_hash in arquivos_por_hash:
                        duplicatas.append(entry.path)
                    else:
                        info_dispositivo = extrair_info_dispositivo(entry.path)
                        arquivos_por_hash[file_hash] = {"path": entry.path, "device": info_dispositivo}
                        if info_dispositivo:
                            origens_descobertas.add(info_dispositivo)
    
    print(f"Encontrados {len(arquivos_por_hash)} arquivos únicos e {len(duplicatas)} duplicatas.")
    
    # 2. Modo Descoberta: Classificar novas origens
    print("\n[PASSO 2/4] Verificando e classificando dispositivos...")
    config_dispositivos = carregar_config_dispositivos()
    novas_descobertas = False
    for origem in sorted(list(origens_descobertas)):
        if origem not in config_dispositivos:
            if not novas_descobertas:
                print("\n--- MODO DESCOBERTA DE DISPOSITIVOS ---")
                novas_descobertas = True
            
            if origem == "whatsapp":
                print(f"> Origem 'whatsapp' será classificada como [WHATSAPP].")
                config_dispositivos[origem] = "whatsapp"
                continue

            while True:
                try:
                    resposta = input(f"Origem encontrada: '{origem}'. É um dispositivo pessoal seu? (s/n): ").lower()
                    if resposta == 's':
                        config_dispositivos[origem] = "pessoal"
                        print(f"> OK! '{origem}' será tratado como [PESSOAL].\n")
                        break
                    elif resposta == 'n':
                        config_dispositivos[origem] = "terceiros"
                        print(f"> OK! '{origem}' será tratado como [TERCEIROS].\n")
                        break
                except KeyboardInterrupt: print("\nOperação cancelada."); return
    
    if novas_descobertas:
        salvar_config_dispositivos(config_dispositivos)
        print("--- Descoberta Concluída! Suas preferências foram salvas. ---")

    # 3. Planejamento da Organização
    print("\n[PASSO 3/4] Planejando a organização e renomeação dos arquivos...")
    plano_movimentacao = []
    contadores = {cat: 0 for cat in PREFIXOS.keys()}

    for f_hash, f_info in arquivos_por_hash.items():
        device_info = f_info["device"]
        categoria = "desconhecido" # Padrão
        if device_info and device_info in config_dispositivos:
            categoria = config_dispositivos[device_info]
        
        contadores[categoria] += 1
        data_imagem = obter_data_imagem(f_info["path"])
        ano = data_imagem.strftime('%Y')
        mes = data_imagem.strftime('%m_%B')
        
        pasta_destino_relativa = PASTAS[categoria]
        pasta_destino_completa = os.path.join(pasta_destino_relativa, ano, mes)
        
        nome_original = os.path.basename(f_info["path"])
        novo_nome = f"{PREFIXOS[categoria]}_{nome_original}"
        
        plano_movimentacao.append({"de": f_info["path"], "para": os.path.join(pasta_destino_completa, novo_nome)})

    # 4. Relatório e Confirmação
    print("\n--- RELATÓRIO DE AÇÕES ---")
    print(f"Serão movidas {len(duplicatas)} duplicatas para a pasta '{PASTAS['duplicatas']}'.")
    print("Os arquivos únicos serão RENOMEADOS com um prefixo e organizados:")
    if contadores['pessoal'] > 0: print(f"  - {contadores['pessoal']} imagens -> '{PASTAS['pessoal']}' com prefixo {PREFIXOS['pessoal']}.")
    if contadores['terceiros'] > 0: print(f"  - {contadores['terceiros']} imagens -> '{PASTAS['terceiros']}' com prefixo {PREFIXOS['terceiros']}.")
    if contadores['whatsapp'] > 0: print(f"  - {contadores['whatsapp']} imagens -> '{PASTAS['whatsapp']}' com prefixo {PREFIXOS['whatsapp']}.")
    if contadores['desconhecido'] > 0: print(f"  - {contadores['desconhecido']} imagens -> '{PASTAS['desconhecido']}' com prefixo {PREFIXOS['desconhecido']}.")
    print("\nNENHUMA ALTERAÇÃO FOI FEITA AINDA.")

    try:
        confirmacao = input("\nVocê aprova a execução deste plano? (s/n): ").lower()
        if confirmacao != 's': print("\nOperação cancelada."); return
    except KeyboardInterrupt: print("\nOperação cancelada."); return

    # 5. Execução
    print("\n[PASSO 4/4] Executando o plano de organização...")
    pastas_a_criar = set(p for p in PASTAS.values())
    for item in plano_movimentacao:
        pastas_a_criar.add(os.path.dirname(item["para"]))
    for pasta in pastas_a_criar: os.makedirs(pasta, exist_ok=True)

    for duplicata in duplicatas:
        shutil.move(duplicata, os.path.join(PASTAS['duplicatas'], os.path.basename(duplicata)))
    print(f"✓ {len(duplicatas)} duplicatas movidas.")

    for item in plano_movimentacao:
        shutil.move(item["de"], item["para"])
    print(f"✓ {len(plano_movimentacao)} arquivos únicos renomeados e organizados.")

    print("\n--- ORGANIZAÇÃO CONCLUÍDA! ---")
    input("Pressione Enter para sair.")

if __name__ == "__main__":
    main()
