
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    cohen_kappa_score
)


BASE = Path(
    "data/processed/publicacoes_sentimentos.csv"
)

VALIDACAO = Path(
    "data/processed/amostra_validada.csv"
)

OUTPUTS = Path("outputs")
GRAFICOS = OUTPUTS / "graficos"

CLASSES = [
    "Positivo",
    "Neutro",
    "Negativo"
]


def main():

    print("=" * 60)
    print("MINHA VITRINE ANALYTICS")
    print("AVALIACAO DO MODELO DE SENTIMENTOS")
    print("=" * 60)

    OUTPUTS.mkdir(
        parents=True,
        exist_ok=True
    )

    GRAFICOS.mkdir(
        parents=True,
        exist_ok=True
    )

    # Carregar a base classificada pelo modelo
    modelo = pd.read_csv(
        BASE,
        encoding="utf-8-sig"
    )

    # Carregar a planilha revisada
    # Detectar virgula ou ponto e virgula
    manual = pd.read_csv(
        VALIDACAO,
        encoding="utf-8-sig",
        sep=None,
        engine="python",
        dtype={"id_publicacao": str}
    )

    manual.columns = (
        manual.columns.str.strip()
    )

    obrigatorias = [
        "id_publicacao",
        "relevante_para_olx",
        "sentimento_manual",
        "sentimento_sobre_olx",
        "tema_identificado"
    ]

    faltantes = [
        c for c in obrigatorias
        if c not in manual.columns
    ]

    if faltantes:
        raise ValueError(
            f"Colunas ausentes: {faltantes}"
        )

    if len(manual) != 60:
        raise ValueError(
            "A amostra deve conter 60 publicacoes."
        )

    if manual["id_publicacao"].duplicated().any():
        raise ValueError(
            "Existem IDs duplicados na amostra."
        )

    for coluna in obrigatorias:

        manual[coluna] = (
            manual[coluna]
            .fillna("")
            .astype(str)
            .str.strip()
        )

        if manual[coluna].eq("").any():
            raise ValueError(
                f"Existem campos vazios em {coluna}"
            )

    manual["sentimento_manual"] = (
        manual["sentimento_manual"].str.capitalize()
    )

    if not manual["sentimento_manual"].isin(
        CLASSES
    ).all():
        raise ValueError(
            "Existem sentimentos manuais invalidos."
        )

    manual["relevante_para_olx"] = (
        manual["relevante_para_olx"].str.capitalize()
    )

    if not manual["relevante_para_olx"].isin(
        ["Sim", "Não", "Nao"]
    ).all():
        raise ValueError(
            "Existem valores de relevancia invalidos."
        )

    manual["sentimento_sobre_olx"] = (
        manual["sentimento_sobre_olx"]
        .str.capitalize()
    )

    if not manual["sentimento_sobre_olx"].isin(
        CLASSES + ["Não aplicável", "Nao aplicavel"]
    ).all():
        raise ValueError(
            "Existem sentimentos sobre OLX invalidos."
        )

    # Relacionar as bases pelo identificador
    comparacao = manual.merge(
        modelo[
            [
                "id_publicacao",
                "sentimento",
                "confianca_sentimento",
                "grupo_pesquisa"
            ]
        ],
        on="id_publicacao",
        how="inner",
        validate="one_to_one"
    )

    if len(comparacao) != 60:
        raise ValueError(
            "Nem todos os IDs foram encontrados."
        )

    if not comparacao["grupo_pesquisa"].eq(
        "OLX"
    ).all():
        raise ValueError(
            "A amostra contem registros fora do grupo OLX."
        )

    if not comparacao["sentimento"].isin(
        CLASSES
    ).all():
        raise ValueError(
            "Existem previsoes fora das classes esperadas."
        )

    print("\nPublicacoes avaliadas:", len(comparacao))

    y_real = comparacao["sentimento_manual"]
    y_previsto = comparacao["sentimento"]

    # Calcular acuracia
    acuracia = accuracy_score(
        y_real,
        y_previsto
    )

    # Calcular concordancia de Cohen
    kappa = cohen_kappa_score(
        y_real,
        y_previsto,
        labels=CLASSES
    )

    comparacao["acerto"] = (
        y_real == y_previsto
    ).astype(int)

    acertos = int(comparacao["acerto"].sum())
    erros = len(comparacao) - acertos

    print("\n" + "=" * 60)
    print("METRICAS DE AVALIACAO")
    print("=" * 60)

    print("Acertos:", acertos)
    print("Erros:", erros)
    print(f"Acuracia: {acuracia:.2%}")
    print(f"Kappa de Cohen: {kappa:.4f}")

    # Precisao, Recall e F1-Score
    relatorio = classification_report(
        y_real,
        y_previsto,
        labels=CLASSES,
        zero_division=0
    )

    print("\nRelatorio de classificacao:")
    print(relatorio)

    metricas = classification_report(
        y_real,
        y_previsto,
        labels=CLASSES,
        zero_division=0,
        output_dict=True
    )

    pd.DataFrame(metricas).transpose().to_csv(
        OUTPUTS / "metricas_validacao.csv",
        encoding="utf-8-sig"
    )

    # Matriz de confusao
    matriz = confusion_matrix(
        y_real,
        y_previsto,
        labels=CLASSES
    )

    print("\nMatriz de confusao:")
    print(matriz)

    fig, ax = plt.subplots(
        figsize=(8, 6)
    )

    sns.heatmap(
        matriz,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=CLASSES,
        yticklabels=CLASSES,
        ax=ax
    )

    ax.set_xlabel("Classificação do modelo")
    ax.set_ylabel("Classificação de referência")

    ax.set_title(
        "Matriz de confusão - OLX"
    )

    fig.tight_layout()

    fig.savefig(
        GRAFICOS / "09_matriz_confusao.png",
        dpi=300
    )

    plt.close(fig)

    # Avaliar relevancia das publicacoes
    relevantes = comparacao[
        "relevante_para_olx"
    ].eq("Sim")

    total_relevantes = int(
        relevantes.sum()
    )

    print("\n" + "=" * 60)
    print("RELEVANCIA E PERCEPCAO DA MARCA")
    print("=" * 60)

    print("Publicacoes relevantes:", total_relevantes)

    print(
        "Taxa de relevancia:",
        f"{relevantes.mean():.2%}"
    )

    # Sentimento especificamente sobre a marca
    sentimento_marca = (
        comparacao.loc[
            relevantes,
            "sentimento_sobre_olx"
        ].value_counts()
    )

    print("\nSentimento direcionado a OLX:")
    print(sentimento_marca)

    sentimento_marca.to_csv(
        OUTPUTS / "sentimento_validado_olx.csv",
        encoding="utf-8-sig"
    )

    # Principais temas identificados
    temas = (
        comparacao.loc[
            relevantes,
            "tema_identificado"
        ].value_counts()
    )

    print("\nTemas identificados:")
    print(temas)

    temas.to_csv(
        OUTPUTS / "temas_validacao.csv",
        encoding="utf-8-sig"
    )

    # Salvar comparacao sem o texto original
    comparacao.drop(
        columns=["texto"],
        errors="ignore"
    ).to_csv(
        OUTPUTS / "comparacao_validacao.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("\nArquivos de avaliacao gerados.")
    print("Avaliacao finalizada com sucesso.")


if __name__ == "__main__":
    main()
