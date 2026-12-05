
import os
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Recuperar a chave armazenada no GitHub Secrets
api_key = os.getenv("YOUTUBE_API_KEY")

if not api_key:
    raise RuntimeError("Chave da API não configurada.")

# Inicializar a API do YouTube
youtube = build(
    "youtube",
    "v3",
    developerKey=api_key
)

try:
    print("=" * 60)
    print("PROJETO MINHA VITRINE ANALYTICS")
    print("Teste de conexão com o YouTube")
    print("=" * 60)

    # Pesquisar vídeos relacionados ao tema do projeto
    resposta = youtube.search().list(
        part="snippet",
        q="Como vender na OLX Brasil",
        type="video",
        relevanceLanguage="pt",
        regionCode="BR",
        maxResults=5
    ).execute()

    print("\nConexão realizada com sucesso!")
    print("\nVídeos encontrados:\n")

    for numero, item in enumerate(resposta["items"], start=1):
        titulo = item["snippet"]["title"]
        video_id = item["id"]["videoId"]
        canal = item["snippet"]["channelTitle"]
        data = item["snippet"]["publishedAt"]

        print(f"Vídeo {numero}")
        print(f"Título: {titulo}")
        print(f"Canal: {canal}")
        print(f"Data: {data}")
        print(f"ID: {video_id}")
        print(f"URL: https://www.youtube.com/watch?v={video_id}")
        print("-" * 60)

except HttpError as erro:
    print(f"Erro HTTP: {erro.resp.status}")
    print("Não foi possível realizar a consulta.")
