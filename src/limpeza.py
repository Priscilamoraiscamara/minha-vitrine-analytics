
import pandas as pd
import janitor
import re

from pathlib import Path


# Arquivos de entrada e saida
ENTRADA = Path(
    "data/processed/publicacoes_bluesky.csv"
)

SAIDA = Path(
    "data/processed/publicacoes_limpas.csv"
)


def limpar_dados():

    print("=" * 60)
    print("MINHA VITRINE ANALYTICS")
    print("LIMPEZA E ESTRUTURACAO DOS DADOS")
    print("=" * 60)

    if not ENTRADA.exists():
        raise FileNotFoundError(
            "Arquivo de coleta nao encontrado."
        )

    # 1. Carregar a base de dados
    df = pd.read_csv(
        ENTRADA,
        encoding="utf-8-sig",
        keep_default_na=False
    )

    total_inicial = len(df)

    print(f"\nRegistros iniciais: {total_inicial}")

    # 2. Padronizar nomes das colunas
    df = df.clean_names()

    print("\nColunas padronizadas com PyJanitor:")
    print(list(df.columns))

    # 3. Identificar campos vazios
    # O CSV original nao distingue perfeitamente
    # valores ausentes de strings vazias.

    df["texto"] = df["texto"].astype("string")

    vazios = (
        df["texto"].str.strip().eq("")
    ).fillna(False)

    print(
        "\nTextos vazios:",
        int(vazios.sum())
    )

    # Converter textos vazios em valores ausentes
    df.loc[vazios, "texto"] = pd.NA

    nulos_texto = int(
        df["texto"].isna().sum()
    )

    print("Textos ausentes:", nulos_texto)

    # Excluir registros sem texto primario
    df = df.dropna(
        subset=["texto"]
    ).copy()

    # 4. Normalizar espacos em branco
    df["texto"] = (
        df["texto"]
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # 5. Remover registros sem autor ou ID
    identificadores_invalidos = (
        df["autor_hash"].isna()
        | df["autor_hash"].eq("")
        | df["id_publicacao"].isna()
        | df["id_publicacao"].eq("")
    )

    total_ids_invalidos = int(
        identificadores_invalidos.sum()
    )

    df = df.loc[
        ~identificadores_invalidos
    ].copy()

    print(
        "Identificadores invalidos:",
        total_ids_invalidos
    )

    # 6. Eliminar IDs repetidos
    antes_ids = len(df)

    df = df.drop_duplicates(
        subset=["id_publicacao"]
    ).copy()

    duplicados_id = antes_ids - len(df)

    # 7. Eliminar textos repetidos do mesmo autor
    df["texto_comparacao"] = (
        df["texto"].str.casefold()
    )

    antes_duplicados = len(df)

    df = df.drop_duplicates(
        subset=[
            "autor_hash",
            "texto_comparacao"
        ],
        keep="first"
    ).copy()

    duplicados_autor = (
        antes_duplicados - len(df)
    )

    df = df.drop(
        columns=["texto_comparacao"]
    )

    print(
        "\nDuplicidades por ID:",
        duplicados_id
    )

    print(
        "Textos repetidos do mesmo autor:",
        duplicados_autor
    )

    # 8. Tratamento dos indicadores numericos
    colunas_numericas = [
        "curtidas",
        "respostas",
        "republicacoes"
    ]

    print("\nTratamento de indicadores:")

    for coluna in colunas_numericas:

        df[coluna] = pd.to_numeric(
            df[coluna],
            errors="coerce"
        )

        # Valores negativos ou fracionarios
        # sao invalidos para contagens.
        invalidos = (
            (df[coluna] < 0)
            | (df[coluna] % 1 != 0)
        )

        df.loc[invalidos, coluna] = pd.NA

        # Indicador de valor ausente ou invalido
        df[f"{coluna}_na"] = (
            df[coluna].isna().astype(int)
        )

        quantidade_nulos = int(
            df[coluna].isna().sum()
        )

        # Imputacao com zero, preservando indicador
        df[coluna] = (
            df[coluna]
            .fillna(0)
            .astype(int)
        )

        print(
            f"{coluna}: "
            f"{quantidade_nulos} valores imputados"
        )

    # 9. Padronizar campos de data
    for coluna in [
        "data_publicacao",
        "data_coleta"
    ]:

        df[coluna] = pd.to_datetime(
            df[coluna],
            errors="coerce",
            utc=True,
            format="mixed"
        )

        df[f"{coluna}_na"] = (
            df[coluna].isna().astype(int)
        )

    # 10. Engenharia de atributos
    df["quantidade_caracteres"] = (
        df["texto"].str.len()
    )

    df["quantidade_palavras"] = (
        df["texto"].str.split().str.len()
    )

    df["ano_publicacao"] = (
        df["data_publicacao"].dt.year
    )

    df["mes_publicacao"] = (
        df["data_publicacao"].dt.month
    )

    # Indicador agregado de interacoes
    df["engajamento_total"] = (
        df["curtidas"]
        + df["respostas"]
        + df["republicacoes"]
    )

    # Indicar engajamento parcialmente imputado
    df["engajamento_incompleto"] = (
        df[
            [
                "curtidas_na",
                "respostas_na",
                "republicacoes_na"
            ]
        ].max(axis=1)
    )

    # 11. Verificar mencoes a marca
    df["menciona_olx"] = (
        df["texto"]
        .str.contains(
            r"\bolx\b",
            case=False,
            regex=True,
            na=False
        )
        .astype(int)
    )

    # 12. Ordenar os registros
    df = df.sort_values(
        by="data_publicacao",
        ascending=True
    ).reset_index(drop=True)

    # 13. Salvar a base limpa
    SAIDA.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        SAIDA,
        index=False,
        encoding="utf-8-sig"
    )

    # 14. Apresentar resumo
    total_final = len(df)

    removidos = total_inicial - total_final

    percentual = (
        total_final / total_inicial * 100
        if total_inicial else 0
    )

    print("\n" + "=" * 60)
    print("RESULTADO DA LIMPEZA")
    print("=" * 60)

    print("Registros iniciais:", total_inicial)
    print("Registros removidos:", removidos)
    print("Registros finais:", total_final)

    print(
        f"Aproveitamento da base: "
        f"{percentual:.2f}%"
    )

    print("\nDistribuicao por grupo:")

    print(
        df["grupo_pesquisa"].value_counts()
    )

    print(
        "\nDatas de publicacao invalidas:",
        int(df["data_publicacao_na"].sum())
    )

    print(
        "Media de palavras por publicacao:",
        round(
            df["quantidade_palavras"].mean(),
            2
        )
    )

    print("\nPeriodo das publicacoes:")

    print(
        "Inicio:",
        df["data_publicacao"].min()
    )

    print(
        "Fim:",
        df["data_publicacao"].max()
    )

    print(f"\nArquivo gerado: {SAIDA}")

    print("\nLimpeza finalizada com sucesso.")

    return df


if __name__ == "__main__":
    limpar_dados()
