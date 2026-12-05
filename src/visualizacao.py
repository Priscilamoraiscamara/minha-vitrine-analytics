
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path


ENTRADA = Path(
    "data/processed/publicacoes_sentimentos.csv"
)

OUTPUTS = Path("outputs")
GRAFICOS = OUTPUTS / "graficos"

ORDEM = [
    "Positivo",
    "Neutro",
    "Negativo",
    "Nao classificado"
]

CORES = {
    "Positivo": "#16A34A",
    "Neutro": "#94A3B8",
    "Negativo": "#DC5252",
    "Nao classificado": "#D4B15B"
}

sns.set_theme(style="whitegrid")


def salvar_grafico(fig, nome):

    fig.tight_layout()

    caminho = GRAFICOS / nome

    fig.savefig(
        caminho,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print(f"Grafico gerado: {caminho}")


def sentimentos_gerais(df):

    contagem = (
        df["sentimento"]
        .value_counts()
        .reindex(ORDEM, fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(10, 7))

    ax.pie(
        contagem.values,
        labels=[
            "Positivo",
            "Neutro",
            "Negativo",
            "Não classificado"
        ],
        colors=[CORES[s] for s in ORDEM],
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={
            "width": 0.55,
            "edgecolor": "white"
        }
    )

    ax.text(
        0, 0,
        f"{len(df):,}".replace(",", "."),
        ha="center",
        va="center",
        fontsize=24,
        fontweight="bold"
    )

    ax.set_title(
        "Distribuição geral dos sentimentos",
        fontsize=16,
        fontweight="bold"
    )

    salvar_grafico(
        fig,
        "01_sentimentos_gerais.png"
    )


def sentimentos_por_grupo(df):

    tabela = pd.crosstab(
        df["grupo_pesquisa"],
        df["sentimento"],
        normalize="index"
    ) * 100

    tabela = tabela.reindex(
        columns=ORDEM,
        fill_value=0
    )

    fig, ax = plt.subplots(figsize=(11, 6))

    tabela.plot(
        kind="barh",
        stacked=True,
        color=[CORES[s] for s in ORDEM],
        ax=ax
    )

    for container in ax.containers:

        rotulos = [
            f"{barra.get_width():.1f}%"
            if barra.get_width() >= 5
            else ""
            for barra in container
        ]

        ax.bar_label(
            container,
            labels=rotulos,
            label_type="center",
            color="white",
            fontweight="bold"
        )

    ax.set_title(
        "Sentimentos por grupo de pesquisa",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Percentual de publicações")
    ax.set_ylabel("")
    ax.set_xlim(0, 100)

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.15),
        ncol=4
    )

    salvar_grafico(
        fig,
        "02_sentimentos_por_grupo.png"
    )


def grafico_tfidf(grupo, tipo, numero):

    nome = grupo.lower().replace(" ", "_")

    arquivo = OUTPUTS / (
        f"top20_{tipo}_{nome}.csv"
    )

    if not arquivo.exists():
        raise FileNotFoundError(arquivo)

    dados = pd.read_csv(
        arquivo,
        encoding="utf-8-sig"
    )

    dados = (
        dados.sort_values(
            "peso_tfidf",
            ascending=False
        )
        .head(15)
        .sort_values("peso_tfidf")
    )

    if dados.empty:
        print(f"Ranking vazio: {arquivo}")
        return

    fig, ax = plt.subplots(figsize=(11, 8))

    ax.barh(
        dados["termo"],
        dados["peso_tfidf"],
        color="#2563EB"
        if grupo == "OLX"
        else "#0D9488"
    )

    ax.set_title(
        f"Top 15 {tipo}s — {grupo}",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Peso médio TF-IDF")
    ax.set_ylabel("Termos reduzidos por stemming")

    salvar_grafico(
        fig,
        f"{numero}_{tipo}_{nome}.png"
    )


def evolucao_temporal(df):

    base = df.copy()

    base["data_publicacao"] = pd.to_datetime(
        base["data_publicacao"],
        errors="coerce",
        utc=True
    )

    base = base.dropna(
        subset=["data_publicacao"]
    )

    base["mes"] = (
        base["data_publicacao"]
        .dt.tz_convert(None)
        .dt.to_period("M")
        .dt.to_timestamp()
    )

    mensal = (
        base.groupby(
            ["mes", "grupo_pesquisa"]
        )
        .size()
        .unstack(fill_value=0)
        .sort_index()
    )

    # Incluir meses sem registros
    meses = pd.date_range(
        mensal.index.min(),
        mensal.index.max(),
        freq="MS"
    )

    mensal = mensal.reindex(
        meses,
        fill_value=0
    )

    mensal.index.name = "mes"

    mensal.to_csv(
        OUTPUTS / "evolucao_mensal.csv",
        encoding="utf-8-sig"
    )

    fig, ax = plt.subplots(figsize=(13, 6))

    for grupo in mensal.columns:

        ax.plot(
            mensal.index,
            mensal[grupo],
            marker="o",
            markersize=3,
            label=grupo
        )

    ax.set_title(
        "Evolução mensal das publicações na amostra",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Mês da publicação (UTC)")
    ax.set_ylabel("Quantidade de publicações")
    ax.legend()

    fig.autofmt_xdate()

    salvar_grafico(
        fig,
        "07_evolucao_temporal.png"
    )

    print("\nPICOS MENSAIS DA AMOSTRA")

    for grupo in mensal.columns:

        print(f"\nGrupo: {grupo}")

        print(
            mensal[grupo]
            .nlargest(5)
            .to_string()
        )


def confianca_modelo(df):

    confianca = pd.to_numeric(
        df["confianca_sentimento"],
        errors="coerce"
    ).dropna()

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.hist(
        confianca,
        bins=20,
        color="#2563EB",
        edgecolor="white"
    )

    ax.axvline(
        0.60,
        color="#DC5252",
        linestyle="--",
        linewidth=2,
        label="Limiar de confiança: 60%"
    )

    ax.axvline(
        confianca.mean(),
        color="#16A34A",
        linestyle="--",
        linewidth=2,
        label=f"Média: {confianca.mean():.2%}"
    )

    ax.set_title(
        "Distribuição da confiança do modelo",
        fontsize=16,
        fontweight="bold"
    )

    ax.set_xlabel("Confiança da classificação")
    ax.set_ylabel("Quantidade de publicações")
    ax.legend()

    salvar_grafico(
        fig,
        "08_confianca_modelo.png"
    )


def imprimir_rankings():

    print("\n" + "=" * 60)
    print("PRINCIPAIS TERMOS TF-IDF")
    print("=" * 60)

    for grupo in ["olx", "mercado_digital"]:

        for tipo in ["unigrama", "bigrama"]:

            arquivo = OUTPUTS / (
                f"top20_{tipo}_{grupo}.csv"
            )

            dados = pd.read_csv(
                arquivo,
                encoding="utf-8-sig"
            )

            print(f"\nGrupo: {grupo}")
            print(f"Tipo: {tipo}")

            print(
                dados[
                    [
                        "termo",
                        "peso_tfidf",
                        "frequencia_documental"
                    ]
                ]
                .head(15)
                .to_string(index=False)
            )


def main():

    print("=" * 60)
    print("MINHA VITRINE ANALYTICS")
    print("GERACAO DE GRAFICOS E INDICADORES")
    print("=" * 60)

    GRAFICOS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(
        ENTRADA,
        encoding="utf-8-sig"
    )

    print("\nPublicacoes analisadas:", len(df))

    sentimentos_gerais(df)
    sentimentos_por_grupo(df)

    grafico_tfidf("OLX", "unigrama", "03")
    grafico_tfidf("OLX", "bigrama", "04")

    grafico_tfidf(
        "Mercado Digital",
        "unigrama",
        "05"
    )

    grafico_tfidf(
        "Mercado Digital",
        "bigrama",
        "06"
    )

    evolucao_temporal(df)
    confianca_modelo(df)
    imprimir_rankings()

    print("\n" + "=" * 60)
    print("RESULTADO FINAL")
    print("=" * 60)

    print(
        "Graficos disponiveis:",
        len(list(GRAFICOS.glob("*.png")))
    )

    print("Diretorio:", GRAFICOS)
    print("Visualizacao finalizada com sucesso.")


if __name__ == "__main__":
    main()
