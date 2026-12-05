
import os
import time
from atproto import Client

handle = os.getenv("BLUESKY_HANDLE", "").strip()
password = os.getenv("BLUESKY_APP_PASSWORD", "").strip()

print("=" * 60)
print("MINHA VITRINE ANALYTICS")
print("Teste autenticado - Bluesky")
print("=" * 60)

if not handle or not password:
    raise RuntimeError("Credenciais nao configuradas.")

client = Client()

try:
    client.login(handle, password)
    print("\nAutenticacao realizada com sucesso!")

except Exception as erro:
    print(f"Falha na autenticacao: {type(erro).__name__}")
    raise SystemExit(1) from None

termos = [
    "OLX",
    "vender na OLX",
    "anuncio OLX",
    "golpe OLX",
    "vender online",
    "divulgacao de produtos",
    "pequenos empreendedores"
]

publicacoes_unicas = set()

for termo in termos:

    print("\n" + "-" * 60)
    print(f"Termo pesquisado: {termo}")

    try:
        resposta = client.app.bsky.feed.search_posts(
            {
                "q": termo,
                "limit": 100,
                "lang": "pt",
                "sort": "latest"
            }
        )

        print("Consulta realizada com sucesso.")
        print(f"Publicacoes retornadas: {len(resposta.posts)}")

        for publicacao in resposta.posts:
            publicacoes_unicas.add(publicacao.uri)

    except Exception as erro:
        print(f"Falha na consulta: {type(erro).__name__}")
        break

    time.sleep(3)

print("\n" + "=" * 60)
print("RESULTADO CONSOLIDADO")
print("=" * 60)
print(f"Publicacoes unicas: {len(publicacoes_unicas)}")
print("Teste finalizado.")
