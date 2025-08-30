# 📂 Organizador de Arquivos

Um utilitário simples e poderoso para Windows que ajuda a organizar suas fotos e outros arquivos, removendo duplicatas e renomeando-os de forma inteligente.

![Screenshot da Interface do App](https://i.imgur.com/URL_DA_SUA_IMAGEM_AQUI.png )
*(Dica: Tire um print da sua aplicação, suba para um site como o [Imgur](https://imgur.com/upload ) e cole o link aqui para ter uma imagem no seu README!)*

---

## ✨ Funcionalidades Principais

*   **Interface Gráfica Simples:** Fácil de usar, sem necessidade de linha de comando.
*   **Organização Inteligente:** Renomeia seus arquivos para um formato padronizado (`YYYYMMDD_ORIGEM_NomeOriginal.ext`), colocando todos em uma única pasta para fácil visualização e triagem.
*   **Detecção de Duplicatas:** Encontra arquivos 100% idênticos (baseado em hash) e os move para uma pasta de quarentena, limpando seu espaço em disco.
*   **Modo Flexível:** Escolha entre fazer a organização completa ou apenas executar a limpeza de duplicatas, preservando sua estrutura de pastas original.
*   **Análise Profunda:** O programa navega por todas as subpastas do diretório de origem, garantindo que nenhum arquivo seja esquecido.
*   **Portátil:** Distribuído como um único arquivo `.exe`, não requer instalação nem Python no computador do usuário.

## 📥 Como Baixar e Usar

1.  **Baixe o Executável:** Vá para a seção de [**Releases**](https://github.com/SEU_USUARIO/SEU_REPOSITORIO/releases ) deste repositório.
2.  **Faça o Download:** Na última versão, baixe o arquivo `OrganizadorDeArquivos.exe` da seção "Assets".
3.  **Execute:** Salve o arquivo em qualquer lugar do seu computador e dê um duplo clique para executá-lo. Não é necessário instalar nada!

### Guia Rápido de Uso
1.  Clique em **"Selecionar..."** para escolher a **Pasta de Origem** (onde estão os arquivos bagunçados).
2.  Clique em **"Selecionar..."** para escolher a **Pasta de Destino** (um local vazio onde as pastas "Fotos Organizadas" e "Duplicatas" serão criadas).
3.  Marque a opção **"Apenas encontrar e mover duplicatas"** se você NÃO quiser que o programa renomeie e mova os arquivos únicos.
4.  Clique em **"Iniciar Organização"** e acompanhe o progresso na área de log.

**Atenção:** É sempre recomendado fazer um backup dos seus arquivos importantes antes de executar qualquer ferramenta de organização em massa.

## 🛠️ Para Desenvolvedores

Este projeto foi construído com Python e utiliza as seguintes tecnologias:

*   **Lógica Principal:** Python 3
*   **Interface Gráfica (GUI):** Tkinter
*   **Leitura de Metadados:** `exifread`
*   **Manipulação de Imagens:** `Pillow`
*   **Empacotamento:** `PyInstaller`

### Como Executar o Código-Fonte
1.  Clone o repositório: `git clone https://github.com/SEU_USUARIO/SEU_REPOSITORIO.git`
2.  Navegue até a pasta: `cd SEU_REPOSITORIO`
3.  Crie um ambiente virtual: `python -m venv venv` e ative-o.
4.  Instale as dependências: `pip install -r requirements.txt` *(você precisará criar este arquivo, veja abaixo )*
5.  Execute a aplicação: `python app_gui.py`

### Criando o `requirements.txt`
Para facilitar a vida de outros desenvolvedores, crie um arquivo `requirements.txt` com o seguinte comando:
