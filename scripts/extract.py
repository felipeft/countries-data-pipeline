# Responsabilidade:
# Extrair os dados da REST Countries API e armazenar a resposta original 
# em formato JSON na camada raw.

import os
import json
import requests
from pathlib import Path
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

BASE_URL = "https://api.restcountries.com/countries/v5"
LIMIT = 100
TIMEOUT = 10

def obter_dados_da_api(url: str, api_key: str) -> list:
    """
    Realiza requisições GET para a API utilizando paginação (limit/offset) 
    e retorna os dados acumulados contidos na chave 'objects'.

    Args:
        url (str): Endpoint da API a ser consultado.
        api_key (str): Chave de autenticação (Bearer Token).

    Returns:
        list: Dados retornados pela API contendo todos os países (lista de objetos).

    Raises:
        requests.exceptions.RequestException: Caso ocorra algum erro durante a requisição.
        RuntimeError: Caso a estrutura da resposta não seja a esperada.
    """
    dados_completos = []
    offset = 0
    
    headers = {
        "Authorization": f"Bearer {api_key}"
    }

    try:
        while True:
            params = {
                "limit": LIMIT,
                "offset": offset
            }
            
            response = requests.get(
                url, 
                headers=headers, 
                params=params, 
                timeout=TIMEOUT
            )
            response.raise_for_status()
            
            dados = response.json()
            
            # Validações de estrutura e tipagem rigorosas conforme contrato da API
            if "data" not in dados:
                raise RuntimeError("Estrutura inesperada: chave 'data' ausente na resposta.")
            
            dados_data = dados["data"]
            
            if "objects" not in dados_data or "meta" not in dados_data:
                raise RuntimeError("Estrutura inesperada: chaves 'objects' ou 'meta' ausentes em 'data'.")
                
            objetos = dados_data["objects"]
            meta = dados_data["meta"]
            
            if "more" not in meta:
                raise RuntimeError("Estrutura inesperada: chave 'more' ausente em 'meta'.")
                
            # Acumula os objetos retornados
            dados_completos.extend(objetos)
            
            # Verifica condição de parada com base no campo meta.more
            if meta["more"]:
                offset += LIMIT
            else:
                break

        return dados_completos
    
    except requests.exceptions.RequestException as error:
       raise RuntimeError(f"Erro de conexão/requisição ao obter os dados da API: {error}") from error


def salvar_json(dados: list, caminho_arquivo: Path) -> None:
    """
    Salva os dados em formato JSON no caminho especificado.

    Args:
        dados (list): Dados a serem salvos.
        caminho_arquivo (Path): Caminho completo do arquivo JSON.

    Raises:
        RuntimeError: Caso ocorra algum erro durante a criação dos diretórios ou escrita do arquivo.
    """
    try:
        # Garante que o diretório base exista
        caminho_arquivo.parent.mkdir(parents=True, exist_ok=True)

        # Salva o arquivo JSON
        with caminho_arquivo.open(mode="w", encoding="utf-8") as arquivo:
            json.dump(dados, arquivo, indent=4, ensure_ascii=False)

    except OSError as error:
        raise RuntimeError(f"Erro ao salvar o arquivo JSON em '{caminho_arquivo}': {error}") from error


def main() -> None:
    """
    Orquestra o processo de extração dos dados da API e armazenamento
    do JSON bruto na camada raw.
    """
    # Carrega a credencial com segurança
    api_key = os.getenv("RESTCOUNTRIES_API_KEY")
    if not api_key:
        print("Erro: Variável de ambiente 'RESTCOUNTRIES_API_KEY' não encontrada. Verifique seu arquivo .env.")
        return

    caminho_saida = Path("data/raw/countries_raw.json")

    try:
        dados = obter_dados_da_api(BASE_URL, api_key)
        salvar_json(dados, caminho_saida)

        print(f"✓ Dados extraídos com sucesso. Total de registros: {len(dados)}")
        print(f"✓ Arquivo salvo em: {caminho_saida}")

    except RuntimeError as error:
        print(f"✗ {error}")


if __name__ == "__main__":
    main()