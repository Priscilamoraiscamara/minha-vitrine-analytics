
import re
import nltk
import pandas as pd
import unicodedata
import numpy as np

from pathlib import Path
from nltk.corpus import stopwords
from nltk.stem import RSLPStemmer
from nltk.tokenize import RegexpTokenizer
from sklearn.feature_extraction.text import TfidfVectorizer
from scipy.sparse import save_npz


# Configuracao dos arquivos
ENTRADA = Path(
    "data/processed/publicacoes_limpas.csv"
)

SAIDA = Path(
    "data/processed/publicacoes_processadas.csv"
)

OUTPUTS = Path("outputs")


# Recursos linguisticos
nltk.download("stopwords", quiet=True)
nltk.download("rslp", quiet=True)

tokenizador = RegexpTokenizer(r"[^\W\d_]+")
stemmer = RSLPStemmer()

stop_words = set(
    stopwords.words("portuguese")
)

# Preservar negacoes relevantes
stop_words -= {
    "não", "nem", "nunca", "sem"
}

# Stop-words complementares
stop_words.update({
    "pra", "pro", "vc", "vcs",
    "https", "http", "www"
})


def normalizar_texto(texto):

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

    # Normalizacao Unicode e Case Folding
    texto = unicodedata.normalize(
        "NFKC", texto
    ).casefold()

    # Tokenizacao
    tokens = tokenizador.tokenize(texto)

    # Remover stop-words e tokens curtos
    tokens = [
        token
        for token in tokens
        if token not in stop_words
        and len(token) > 2
    ]

    return " ".join(tokens)


def aplicar_stemming(texto):

    return " ".join(
        stemmer.stem(token)
        for token in texto.split()
    )


def gerar_tfidf(df_grupo, grupo):

    print("\n" + "-" * 60)
    print(f"GRUPO: {grupo}")
    print("-" * 60)

    nome = (
        grupo.lower()
        .replace(" ", "_")
    )

    # Excluir documentos sem tokens
    base = df_grupo.loc[
        df_grupo["texto_stemming"]
        .str.strip().ne("")
    ].copy()

    if len(base) < 3:
        print("Documentos insuficientes.")
        return

    # Unigramas e bigramas
    vetorizador = TfidfVectorizer(
        ngram_range=(1, 2),
        min_df=3,
        max_df=0.95,
        max_features=5000,
        tokenizer=str.split,
        token_pattern=None,
        lowercase=False,
        dtype=np.float64
    )

    try:
        matriz = vetorizador.fit_transform(
            base["texto_stemming"]
        )

    except ValueError:
        print("Vocabulario insuficiente.")
        return

    termos = vetorizador.get_feature_names_out()

    # Peso medio de cada termo
    pesos = matriz.mean(axis=0).A1

    frequencias = (
        matriz > 0
    ).sum(axis=0).A1

    ranking = pd.DataFrame({
        "termo": termos,
        "peso_tfidf": pesos,
        "frequencia_documental": frequencias
    })

    ranking["tipo"] = ranking["termo"].apply(
        lambda termo:
        "Bigrama" if " " in termo
        else "Unigrama"
    )

    ranking = ranking.sort_values(
        "peso_tfidf",
        ascending=False
    )

    # Salvar matriz esparsa e vocabulario
    save_npz(
        OUTPUTS / f"matriz_tfidf_{nome}.npz",
        matriz
    )

    pd.DataFrame({
        "indice_coluna": range(len(termos)),
        "termo": termos
    }).to_csv(
        OUTPUTS / f"vocabulario_{nome}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    # Registrar ordem das linhas da matriz
    base[["id_publicacao"]].to_csv(
        OUTPUTS / f"documentos_{nome}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    ranking.to_csv(
        OUTPUTS / f"ranking_tfidf_{nome}.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("Documentos vetorizados:", matriz.shape[0])
    print("Termos no vocabulario:", matriz.shape[1])

    # Separar unigramas e bigramas
    for tipo in ["Unigrama", "Bigrama"]:

        top = ranking.loc[
            ranking["tipo"] == tipo
        ].head(20)

        top.to_csv(
            OUTPUTS / (
                f"top20_{tipo.lower()}_{nome}.csv"
            ),
            index=False,
            encoding="utf-8-sig"
        )

        print(f"{tipo}s identificados:",
              int((ranking["tipo"] == tipo).sum()))


def main():

    print("=" * 60)
    print("MINHA VITRINE ANALYTICS")
    print("PROCESSAMENTO TEXTUAL E TF-IDF")
    print("=" * 60)

    if not ENTRADA.exists():
        raise FileNotFoundError(
            "Base limpa nao encontrada."
        )

    OUTPUTS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(
        ENTRADA,
        encoding="utf-8-sig"
    )

    print("\nRegistros recebidos:", len(df))

    # Normalizacao textual
    df["texto_normalizado"] = df[
        "texto"
    ].apply(normalizar_texto)

    # Reducao flexional
    df["texto_stemming"] = df[
        "texto_normalizado"
    ].apply(aplicar_stemming)

    df["quantidade_tokens"] = df[
        "texto_stemming"
    ].str.split().str.len()

    vazios = df[
        "texto_stemming"
    ].str.strip().eq("")

    df["sem_tokens"] = vazios.astype(int)

    print(
        "Documentos sem tokens:",
        int(vazios.sum())
    )

    print(
        "Media de tokens por documento:",
        round(
            df["quantidade_tokens"].mean(),
            2
        )
    )

    # Preservar o texto original sanitizado
    df.to_csv(
        SAIDA,
        index=False,
        encoding="utf-8-sig"
    )

    # Analisar cada grupo separadamente
    for grupo in ["OLX", "Mercado Digital"]:

        df_grupo = df.loc[
            df["grupo_pesquisa"] == grupo
        ].copy()

        gerar_tfidf(
            df_grupo,
            grupo
        )

    print("\n" + "=" * 60)
    print("RESULTADO DO PROCESSAMENTO")
    print("=" * 60)

    print("Registros processados:", len(df))
    print("Base gerada:", SAIDA)
    print("Resultados TF-IDF:", OUTPUTS)

    print("\nProcessamento finalizado.")


if __name__ == "__main__":
    main()
