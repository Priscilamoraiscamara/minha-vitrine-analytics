
import pandas as pd

from pathlib import Path

ENTRADA = Path(
    "data/processed/publicacoes_sentimentos.csv"
)

SAIDA = Path(
    "data/processed/amostra_validacao.csv"
)

df = pd.read_csv(
    ENTRADA,
    encoding="utf-8-sig"
)

base = df.loc[
    (df["grupo_pesquisa"] == "OLX")
    & (
        df["sentimento"].isin(
            ["Positivo", "Neutro", "Negativo"]
        )
    )
].copy()

# Amostragem aleatoria simples e reproduzivel
amostra = base.sample(
    n=min(60, len(base)),
    random_state=42
)

# Ocultar a previsao do modelo
# para evitar influencia na avaliacao humana
amostra = amostra[
    ["id_publicacao", "texto"]
].copy()

amostra["relevante_para_olx"] = ""
amostra["sentimento_manual"] = ""
amostra["sentimento_sobre_olx"] = ""
amostra["tema_identificado"] = ""

amostra.to_csv(
    SAIDA,
    index=False,
    encoding="utf-8-sig"
)

print("=" * 60)
print("MINHA VITRINE - VALIDACAO MANUAL")
print("=" * 60)
print("Publicacoes selecionadas:", len(amostra))
print("Arquivo gerado:", SAIDA)
print("Amostra pronta para avaliacao.")
