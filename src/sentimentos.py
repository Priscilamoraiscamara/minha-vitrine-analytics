
import pandas as pd
import torch
import re

from pathlib import Path
from transformers import pipeline


# Configuracoes
ENTRADA = Path(
    "data/processed/publicacoes_processadas.csv"
)

SAIDA = Path(
    "data/processed/publicacoes_sentimentos.csv"
)

OUTPUTS = Path("outputs")

MODELO = (
    "cardiffnlp/"
    "twitter-xlm-roberta-base-sentiment"
)

LOTE = 8

LIMIAR_CONFIANCA = 0.60


def preparar_texto(texto):

    if pd.isna(texto):
        return ""

    texto = str(texto)

    # Remover marcadores de sanitizacao
    texto = re.sub(
        r"\[(?:EMAIL_REMOVIDO|CPF_REMOVIDO|"
        r"TELEFONE_REMOVIDO|URL_REMOVIDA|"
        r"USUARIO_REMOVIDO)\]",
        " ",
        texto,
        flags=re.IGNORECASE
    )

    return re.sub(
        r"\s+", " ", texto
    ).strip()


def main():

    print("=" * 60)
    print("MINHA VITRINE ANALYTICS")
    print("ANALISE DE SENTIMENTOS")
    print("=" * 60)

    if not ENTRADA.exists():
        raise FileNotFoundError(
            "Base processada nao encontrada."
        )

    OUTPUTS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(
        ENTRADA,
        encoding="utf-8-sig"
    )

    print("\nPublicacoes recebidas:", len(df))

    # Utilizar o texto sanitizado,
    # preservando o contexto linguistico.
    textos = df["texto"].apply(
        preparar_texto
    ).tolist()

    # Selecionar CPU ou GPU
    dispositivo = (
        0 if torch.cuda.is_available()
        else -1
    )

    print(
        "Dispositivo:",
        "GPU" if dispositivo == 0
        else "CPU"
    )

    print("\nCarregando modelo de IA...")
    print("Modelo:", MODELO)

    classificador = pipeline(
        "sentiment-analysis",
        model=MODELO,
        tokenizer=MODELO,
        device=dispositivo
    )

    print("Modelo carregado com sucesso.")

    mapa_sentimentos = {
        "positive": "Positivo",
        "neutral": "Neutro",
        "negative": "Negativo"
    }

    sentimentos = []
    confiancas = []

    total = len(textos)

    # Classificacao em lotes
    for inicio in range(0, total, LOTE):

        lote = textos[
            inicio:inicio + LOTE
        ]

        validos = [
            texto for texto in lote
            if texto.strip()
        ]

        resultados = []

        if validos:

            resultados = classificador(
                validos,
                truncation=True,
                max_length=512,
                batch_size=LOTE
            )

        indice = 0

        for texto in lote:

            if not texto.strip():

                sentimentos.append(
                    "Nao classificado"
                )

                confiancas.append(None)

                continue

            resultado = resultados[indice]

            indice += 1

            rotulo = (
                resultado["label"].lower()
            )

            sentimento = mapa_sentimentos.get(
                rotulo,
                "Nao classificado"
            )

            sentimentos.append(sentimento)

            confiancas.append(
                float(resultado["score"])
                if sentimento != "Nao classificado"
                else None
            )

        processados = min(
            inicio + LOTE,
            total
        )

        if (
            processados % 40 == 0
            or processados == total
        ):

            percentual = (
                processados / total * 100
            )

            print(
                f"Processados: "
                f"{processados}/{total} "
                f"({percentual:.1f}%)",
                flush=True
            )

    # Adicionar resultados ao DataFrame
    df["sentimento"] = sentimentos

    df["confianca_sentimento"] = (
        confiancas
    )

    # Sinalizar previsoes de baixa confianca
    df["baixa_confianca"] = (
        df["confianca_sentimento"]
        .lt(LIMIAR_CONFIANCA)
        .fillna(False)
        .astype(int)
    )

    df["modelo_sentimento"] = MODELO

    # Salvar base classificada
    df.to_csv(
        SAIDA,
        index=False,
        encoding="utf-8-sig"
    )

    # Gerar resumo consolidado
    resumo = (
        df.groupby(
            ["grupo_pesquisa", "sentimento"]
        )
        .size()
        .reset_index(name="quantidade")
    )

    resumo["percentual"] = (
        resumo["quantidade"]
        / resumo.groupby(
            "grupo_pesquisa"
        )["quantidade"].transform("sum")
        * 100
    ).round(2)

    resumo.to_csv(
        OUTPUTS / "resumo_sentimentos.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Apresentar resultados
    print("\n" + "=" * 60)
    print("RESULTADO DA ANALISE")
    print("=" * 60)

    print("\nTotal analisado:", len(df))

    print("\nDistribuicao geral:")

    print(
        df["sentimento"].value_counts()
    )

    print("\nDistribuicao por grupo:")

    print(
        resumo.to_string(index=False)
    )

    print(
        "\nPrevisoes de baixa confianca:",
        int(df["baixa_confianca"].sum())
    )

    print(
        "Nao classificados:",
        int(
            df["sentimento"]
            .eq("Nao classificado")
            .sum()
        )
    )

    print(
        "Confianca media do modelo:",
        round(
            df["confianca_sentimento"].mean(),
            4
        )
    )

    print("\nArquivo gerado:", SAIDA)

    print(
        "Resumo:",
        OUTPUTS / "resumo_sentimentos.csv"
    )

    print("\nAnalise finalizada com sucesso.")


if __name__ == "__main__":
    main()
