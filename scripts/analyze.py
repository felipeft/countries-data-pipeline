from pathlib import Path

import pandas as pd


def carregar_csv(caminho_arquivo: Path) -> pd.DataFrame:
    """
    Carrega o arquivo CSV processado contendo os dados dos países.

    Args:
        caminho_arquivo (Path): Caminho para o arquivo countries_processed.csv.

    Returns:
        pd.DataFrame: DataFrame contendo os dados dos países.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        pd.errors.EmptyDataError: Se o arquivo estiver vazio.
        pd.errors.ParserError: Se ocorrer erro na leitura do CSV.
    """

    return pd.read_csv(caminho_arquivo)


def panorama_geral(df: pd.DataFrame) -> None:
    """
    Exibe um panorama geral do conjunto de dados.

    Args:
        df (pd.DataFrame): DataFrame contendo os dados dos países.
    """

    print("\n" + "=" * 40)
    print("PANORAMA GERAL")
    print("=" * 40)

    print(f"\nTotal de países: {len(df)}")
    print(f"Total de colunas: {len(df.columns)}")

    print(f"\nQuantidade de regiões: {df['region'].nunique()}")
    print(f"Quantidade de sub-regiões: {df['subregion'].nunique()}")

    print(f"\nRegistros duplicados: {df.duplicated().sum()}")

    print("\nValores ausentes por coluna:")
    print(df.isna().sum())



def analisar_populacao(df: pd.DataFrame) -> None:
    """
    Exibe análises relacionadas à população dos países.

    Args:
        df (pd.DataFrame): DataFrame contendo os dados dos países.
    """

    print("\n" + "=" * 40)
    print("POPULAÇÃO")
    print("=" * 40)

    print("\nTop 10 países mais populosos:")
    print(
        df.nlargest(10, "population")[
            ["common_name", "population"]
        ]
    )

    print("\nTop 10 países menos populosos:")
    print(
        df.nsmallest(10, "population")[
            ["common_name", "population"]
        ]
    )

    print(f"\nPopulação média: {df['population'].mean():,.0f}")

    print(f"Mediana da população: {df['population'].median():,.0f}")



def analisar_regioes(df: pd.DataFrame) -> None:
    """
    Exibe análises relacionadas às regiões dos países.

    Args:
        df (pd.DataFrame): DataFrame contendo os dados dos países.
    """

    print("\n" + "=" * 40)
    print("REGIÕES")
    print("=" * 40)

    print("\nQuantidade de países por região:")
    print(df["region"].value_counts())

    print("\nRegião com maior quantidade de países:")
    print(df["region"].value_counts().head(1))

    print("\nRegião com menor quantidade de países:")
    print(df["region"].value_counts().tail(1))

    print("\nResumo por região:")
    print(
        df.groupby("region")
          .agg(
              quantidade_paises=("common_name", "count"),
              populacao_total=("population", "sum"),
              populacao_media=("population", "mean")
          )
          .sort_values("populacao_total", ascending=False)
    )



def analisar_idiomas(df: pd.DataFrame) -> None:
    """
    Exibe análises relacionadas aos idiomas dos países.

    Args:
        df (pd.DataFrame): DataFrame contendo os dados dos países.
    """

    print("\n" + "=" * 40)
    print("IDIOMAS")
    print("=" * 40)

    idiomas = (
        df["languages"]
        .str.split("; ")
        .explode()
    )

    print("\nQuantidade de idiomas distintos:")
    print(idiomas.nunique())

    print("\nTop 20 idiomas mais frequentes:")
    print(idiomas.value_counts().head(20))




def analisar_moedas(df: pd.DataFrame) -> None:
    """
    Exibe análises relacionadas às moedas dos países.

    Args:
        df (pd.DataFrame): DataFrame contendo os dados dos países.
    """

    print("\n" + "=" * 40)
    print("MOEDAS")
    print("=" * 40)

    moedas = (
        df["currencies"]
        .str.split("; ")
        .explode()
    )

    print("\nQuantidade de moedas distintas:")
    print(moedas.nunique())

    print("\nTop 20 moedas mais utilizadas:")
    print(moedas.value_counts().head(20))



def analisar_fronteiras(df: pd.DataFrame) -> None:
    """
    Exibe análises relacionadas às fronteiras dos países.

    Args:
        df (pd.DataFrame): DataFrame contendo os dados dos países.
    """

    print("\n" + "=" * 40)
    print("FRONTEIRAS")
    print("=" * 40)

    print("\nQuantidade de países sem fronteiras terrestres:")
    print(df["borders"].isna().sum())

    borders = (
        df["borders"]
        .fillna("")
        .str.split("; ")
    )

    df_fronteiras = df.copy()

    df_fronteiras["num_borders"] = borders.apply(
        lambda lista: 0 if lista == [""] else len(lista)
    )

    print("\nPaís com maior quantidade de vizinhos:")

    print(
        df_fronteiras.nlargest(1, "num_borders")[
            ["common_name", "num_borders"]
        ]
    )



def main() -> None:
    """
    Orquestra a etapa de análise do pipeline ETL.
    """

    caminho_csv = Path("data/processed/countries_processed.csv")

    try:
        df = carregar_csv(caminho_csv)

        print("=" * 50)
        print("ANÁLISE DOS DADOS DOS PAÍSES")
        print("=" * 50)

        panorama_geral(df)
        analisar_populacao(df)
        analisar_regioes(df)
        analisar_idiomas(df)
        analisar_moedas(df)
        analisar_fronteiras(df)

        print("\n" + "=" * 50)
        print("Análise concluída com sucesso.")
        print("=" * 50)

    except FileNotFoundError:
        print(f"Erro: arquivo não encontrado: {caminho_csv}")

    except pd.errors.EmptyDataError:
        print("Erro: o arquivo CSV está vazio.")

    except pd.errors.ParserError:
        print("Erro: falha ao interpretar o arquivo CSV.")

    except Exception as erro:
        print(f"Erro inesperado: {erro}")


if __name__ == "__main__":
    main()