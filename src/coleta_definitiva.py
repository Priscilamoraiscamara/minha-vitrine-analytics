
import os
import re
import time
import csv

from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from atproto import Client

from src.governanca import (
    pseudonimizar_autor,
    sanitizar_texto
)


# Configuracoes do projeto
LIMITE_POR_PAGINA = 100
MAX_PAGINAS = 3
INTERVALO = 3

ARQUIVO_SAIDA = Path(
    "data/processed/publicacoes_bluesky.csv"
)

GRUPOS = {
    "OLX": [
        "OLX",
        "vender na OLX",
        "anúncio OLX",
        "golpe OLX",
        "taxas OLX"
    ],
    "Mercado Digital": [
        "vender online",
        "divulgação de produtos",
        "pequenos empreendedores",
        "vender sem redes sociais",
        "comércio local"
    ]
}


def conectar():

    handle = os.getenv("BLUESKY_HANDLE", "").strip()
    senha = os.getenv("BLUESKY_APP_PASSWORD", "").strip()
    salt = os.getenv("HASH_SALT", "").strip()

    if not handle or not senha or not salt:
        raise RuntimeError(
            "Variaveis de ambiente nao configuradas."
        )

    cliente = Client()
    cliente.login(handle, senha)

    return cliente


def coletar(cliente):

    registros = []
    identificadores = set()
    contadores = Counter()

    data_coleta = datetime.now(
        timezone.utc
    ).isoformat()

    interromper = False

    for grupo, termos in GRUPOS.items():

        if interromper:
            break

        print(f"\nGRUPO: {grupo}")
        print("=" * 60)

        for termo in termos:

            if interromper:
                break

            print(f"\nPesquisando: {termo}")

            cursor = None

            for pagina in range(1, MAX_PAGINAS + 1):

                parametros = {
                    "q": termo,
                    "limit": LIMITE_POR_PAGINA,
                    "lang": "pt",
                    "sort": "latest"
                }

                if cursor:
                    parametros["cursor"] = cursor

                try:

                    resposta = (
                        cliente.app.bsky.feed.search_posts(
                            parametros
                        )
                    )

                except Exception as erro:

                    print(
                        f"Consulta interrompida: "
                        f"{type(erro).__name__}"
                    )

                    interromper = True
                    break

                publicacoes = resposta.posts

                print(
                    f"Pagina {pagina}: "
                    f"{len(publicacoes)} retornadas"
                )

                for post in publicacoes:

                    contadores["retornadas"] += 1

                    texto_original = getattr(
                        post.record, "text", None
                    )

                    if not texto_original or not texto_original.strip():
                        contadores["textos_vazios"] += 1
                        continue

                    menciona_olx = bool(
                        re.search(
                            r"\bolx\b",
                            texto_original,
                            re.IGNORECASE
                        )
                    )

                    # Manter a analise da marca separada
                    if grupo == "OLX" and not menciona_olx:
                        contadores["fora_escopo"] += 1
                        continue

                    if grupo != "OLX" and menciona_olx:
                        contadores["fora_escopo"] += 1
                        continue

                    id_protegido = pseudonimizar_autor(
                        post.uri
                    )

                    if id_protegido in identificadores:
                        contadores["duplicadas"] += 1
                        continue

                    texto_seguro = sanitizar_texto(
                        texto_original
                    )

                    autor_hash = pseudonimizar_autor(
                        post.author.did
                    )

                    if texto_seguro != texto_original.strip():
                        contadores["textos_sanitizados"] += 1

                    registro = {
                        "id_publicacao": id_protegido,
                        "autor_hash": autor_hash,
                        "texto": texto_seguro,
                        "data_publicacao": getattr(
                            post.record, "created_at", None
                        ),
                        "data_coleta": data_coleta,
                        "termo_pesquisa": termo,
                        "grupo_pesquisa": grupo,
                        "curtidas": getattr(
                            post, "like_count", None
                        ),
                        "respostas": getattr(
                            post, "reply_count", None
                        ),
                        "republicacoes": getattr(
                            post, "repost_count", None
                        )
                    }

                    registros.append(registro)
                    identificadores.add(id_protegido)

                    contadores["coletadas"] += 1
                    contadores[grupo] += 1

                proximo_cursor = getattr(
                    resposta, "cursor", None
                )

                time.sleep(INTERVALO)

                if (
                    not publicacoes
                    or not proximo_cursor
                    or proximo_cursor == cursor
                ):
                    break

                cursor = proximo_cursor

    return registros, contadores, interromper


def salvar_csv(registros):

    if not registros:
        print("Nenhum registro disponivel para salvar.")
        return

    ARQUIVO_SAIDA.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        ARQUIVO_SAIDA,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=list(registros[0].keys())
        )

        escritor.writeheader()
        escritor.writerows(registros)

    print(f"\nArquivo gerado: {ARQUIVO_SAIDA}")


def main():

    print("=" * 60)
    print("MINHA VITRINE ANALYTICS")
    print("COLETA DEFINITIVA - BLUESKY")
    print("=" * 60)

    cliente = conectar()

    print("\nAutenticacao realizada com sucesso.")

    registros, contadores, interrompida = coletar(
        cliente
    )

    salvar_csv(registros)

    print("\n" + "=" * 60)
    print("RESULTADO DA COLETA")
    print("=" * 60)

    print("Retornadas:", contadores["retornadas"])
    print("Duplicadas:", contadores["duplicadas"])
    print("Fora do escopo:", contadores["fora_escopo"])
    print("Textos vazios:", contadores["textos_vazios"])
    print("Textos sanitizados:", contadores["textos_sanitizados"])
    print("Publicacoes coletadas:", len(registros))

    print("\nDistribuicao por grupo:")
    print("OLX:", contadores["OLX"])
    print("Mercado Digital:", contadores["Mercado Digital"])

    if interrompida:
        print("\nATENCAO: coleta parcial por falha na API.")
    else:
        print("\nColeta finalizada com sucesso.")


if __name__ == "__main__":
    main()
