
import os
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

api_key = os.getenv("YOUTUBE_API_KEY")

youtube = build(
    "youtube",
    "v3",
    developerKey=api_key
)

try:
    pesquisa = youtube.search().list(
        part="snippet",
        q="Como vender na OLX Brasil",
        type="video",
        relevanceLanguage="pt",
        regionCode="BR",
        maxResults=5
    ).execute()

    video_ids = [
        item["id"]["videoId"]
        for item in pesquisa["items"]
    ]

    resposta = youtube.videos().list(
        part="snippet,statistics",
        id=",".join(video_ids)
    ).execute()

    print("=" * 60)
    print("MINHA VITRINE - DISPONIBILIDADE DE DADOS")
    print("=" * 60)

    for item in resposta["items"]:
        titulo = item["snippet"]["title"]
        video_id = item["id"]
        estatisticas = item.get("statistics", {})
        comentarios = estatisticas.get("commentCount")

        print(f"\nVideo: {titulo}")
        print(f"ID: {video_id}")

        if comentarios is None:
            print("Comentarios: indisponiveis")
        else:
            print(f"Comentarios: {comentarios}")

        print("-" * 60)

except HttpError as erro:
    print(f"Erro HTTP: {erro.resp.status}")
