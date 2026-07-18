from pathlib import Path
import json
import pandas as pd


def carregar_json(caminho_arquivo: Path) -> list[dict]:
    """
    Carrega o arquivo JSON bruto contendo os dados dos países.

    Args:
        caminho_arquivo (Path): Caminho para o arquivo countries_raw.json.

    Returns:
        list[dict]: Lista de países carregada a partir do JSON.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        json.JSONDecodeError: Se o conteúdo do arquivo não for um JSON válido.
    """

    with caminho_arquivo.open(mode="r", encoding="utf-8") as arquivo:
        return json.load(arquivo)
    



def transformar_dados(paises: list[dict]) -> pd.DataFrame:
    """
    Transforma os dados brutos dos países em um DataFrame tabular.

    A função seleciona apenas os campos de interesse, normaliza
    estruturas aninhadas (listas e dicionários) e retorna um
    DataFrame pronto para exportação.

    Args:
        paises (list[dict]): Lista contendo os registros dos países.

    Returns:
        pd.DataFrame: DataFrame contendo os dados transformados.
    """

    registros = []

    for pais in paises:

        registro = {
            "common_name": pais["names"]["common"],
            "official_name": pais["names"]["official"],

            "alpha2_code": pais["codes"]["alpha_2"],
            "alpha3_code": pais["codes"]["alpha_3"],

            "capital": "; ".join(
                capital["name"]
                for capital in pais["capitals"]
            ),

            "population": pais["population"],

            "region": pais["region"],

            "subregion": pais["subregion"],

            "languages": "; ".join(
                idioma["name"]
                for idioma in pais["languages"]
            ),

            "currencies": "; ".join(
                moeda["name"]
                for moeda in pais["currencies"]
            ),

            "borders": "; ".join(
                pais["borders"]
            ),

            "latitude": pais["coordinates"]["lat"],

            "longitude": pais["coordinates"]["lng"]
        }

        registros.append(registro)

    return pd.DataFrame(registros)



def salvar_csv(dataframe: pd.DataFrame, caminho_arquivo: Path) -> None:
    """
    Salva o DataFrame transformado em um arquivo CSV.

    Args:
        dataframe (pd.DataFrame): DataFrame contendo os dados transformados.
        caminho_arquivo (Path): Caminho onde o arquivo CSV será salvo.
    """

    caminho_arquivo.parent.mkdir(parents=True, exist_ok=True)

    dataframe.to_csv(
        caminho_arquivo,
        index=False,
        encoding="utf-8"
    )


def main() -> None:
    """
    Executa a etapa de transformação do pipeline ETL.
    """

    caminho_json = Path("data/raw/countries_raw.json")
    caminho_csv = Path("data/processed/countries_processed.csv")

    try:
        paises = carregar_json(caminho_json)

        dataframe = transformar_dados(paises)

        salvar_csv(dataframe, caminho_csv)

        print("✓ Dados transformados com sucesso.")
        print(f"✓ Total de registros: {len(dataframe)}")
        print(f"✓ Arquivo salvo em:\n{caminho_csv}")

    except FileNotFoundError:
        print(f"Erro: arquivo não encontrado: {caminho_json}")

    except json.JSONDecodeError:
        print("Erro: o arquivo JSON é inválido.")

    except Exception as erro:
        print(f"Erro inesperado: {erro}")


if __name__ == "__main__":
    main()