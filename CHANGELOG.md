# Changelog

Todo o histórico de mudanças notáveis neste projeto será documentado neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/en/1.0.0/ ), e este projeto adere ao [Semantic Versioning](https://semver.org/spec/v2.0.0.html ).

---

## [1.0.0] - 2025-08-30

Esta é a primeira versão pública do Organizador de Arquivos.

### ✨ Adicionado (Added)

*   **Criação da Interface Gráfica (GUI):** Interface de usuário criada com Tkinter para facilitar o uso, eliminando a necessidade de linha de comando.
*   **Seleção de Pastas:** Botões para que o usuário selecione interativamente as pastas de Origem e Destino.
*   **Opção de "Apenas Duplicatas":** Checkbox que permite ao usuário escolher entre a organização completa ou apenas a remoção de arquivos duplicados.
*   **Log de Atividades:** Área de texto na interface que mostra o progresso da operação em tempo real.
*   **Lógica de Negócio Refatorada:** O código principal foi separado em `core_logic.py` para desacoplar a lógica da interface.
*   **Empacotamento com PyInstaller:** Scripts e configuração para gerar um executável `.exe` único e portátil para Windows.
*   **Criação do README e CHANGELOG:** Documentação inicial do projeto.

### 🐛 Corrigido (Fixed)

*   **Navegação em Subpastas:** A lógica de escaneamento foi atualizada para usar `os.walk()`, garantindo que todos os arquivos em subdiretórios sejam encontrados.

### 🔄 Alterado (Changed)

*   **Estrutura de Organização:** O sistema de múltiplas pastas foi abandonado em favor de uma estrutura "plana", movendo todos os arquivos para uma única pasta "Fotos Organizadas".
*   **Formato de Renomeação:** Implementado o novo formato de nome de arquivo `YYYYMMDD_ORIGEM_NomeOriginal.ext` para facilitar a ordenação e triagem.

