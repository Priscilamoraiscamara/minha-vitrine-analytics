# Minha Vitrine Analytics

Projeto conclusivo da disciplina Análise de Dados de Redes Sociais para Monitoramento de Marca — Faculdade SENAC. Marca de referência: OLX; fonte: Bluesky. Autora: Priscila Morais Camara.

## Objetivo
Investigar temas e polaridade de publicações sobre a OLX e, complementarmente, sobre comércio digital, para orientar recomendações de gestão e hipóteses de uma vitrine inclusiva. A amostra não representa toda a rede nem pessoas que não usam redes sociais.

## Ambiente e execução
No GitHub Codespaces, a partir da raiz do repositório:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Configure `BLUESKY_HANDLE`, `BLUESKY_APP_PASSWORD` e `HASH_SALT` (64 caracteres hexadecimais aleatórios) em Codespaces Secrets. Não coloque valores no código, no Git ou em capturas. Mantenha o salt original para reproduzir identificadores de uma mesma coleta. Os testes exploratórios de YouTube usam `YOUTUBE_API_KEY` e não integram os resultados finais.

```bash
python -m unittest discover -s tests -v
python -m src.coleta_definitiva
python -m src.limpeza
python -m src.processamento
python -m src.sentimentos
python -m src.visualizacao
python -m src.validacao
```

**Atenção:** esses comandos são para uma nova execução, não para preservar a coleta histórica. Uma nova coleta modifica a amostra e seus resultados. Não execute novamente se o objetivo for entregar o estudo já realizado. NLTK e o modelo Hugging Face precisam de acesso à rede para baixar recursos na primeira execução; inferência local. As dependências originais não estão fixadas por versão.

A validação gera `data/processed/amostra_validacao.csv` (60 registros), sem previsão automática. Revise e preencha as quatro colunas de referência, preserve os IDs e salve em CSV UTF-8 como `data/processed/amostra_validada.csv`. Depois execute `python -m src.avaliacao`. A avaliação histórica usou rótulos sugeridos pelo ChatGPT; não se trata de referência humana independente.

## Organização
- `src/coleta_definitiva.py`: API autenticada, paginação e pausa de 3 s.
- `src/governanca.py`: SHA-256 com salt e regex para PII.
- `src/limpeza.py`: PyJanitor, nulos, duplicatas e atributos.
- `src/processamento.py`: NLTK, RSLP e TF-IDF.
- `src/sentimentos.py`: XLM-RoBERTa multilíngue.
- `src/visualizacao.py`: oito gráficos e evolução mensal.
- `src/validacao.py` e `src/avaliacao.py`: amostra e métricas; nono gráfico.
- `main.py`, `src/coleta.py`, `src/coleta_bluesky.py`: exploração inicial, não o pipeline definitivo.
- `tests/`: testes de governança.

## Resultados históricos (05/12/2026)
2.334 retornos, 2.168 coletados, 2.150 após limpeza (977 OLX e 1.173 Mercado Digital); 2.135 documentos com tokens para vetorização; 2.137 classificados por sentimento; 9 gráficos. Na amostra de 60 publicações OLX, 45 concordâncias (75%), kappa 0,5677 e recall positivo de 10%. A relevância temática foi de 56/60 (93,33%).

## Governança e limitações
Não publicar textos, identificadores, salt, credenciais ou arquivos individuais de comparação. `.gitignore` protege `data/raw/`, `data/processed/` e `outputs/`. SHA-256 com salt é pseudonimização; regex não garante anonimização completa. URLs sem protocolo e nomes/endereços podem permanecer. API oficial, sem scraping HTML. O código interrompe consultas diante de exceções, mas não diferencia explicitamente 403 e 429. Não há comprovação de consulta prévia ao robots.txt; tentativa retrospectiva de acesso aos hosts bsky.app, bsky.social e public.api.bsky.app não retornou conteúdo acessível. Não inferir autorização a partir disso. Manter dados restritos e eliminar após a avaliação, conforme regras institucionais aplicáveis.

## Referências
- https://endpoints.bsky.app/
- https://huggingface.co/cardiffnlp/twitter-xlm-roberta-base-sentiment
- https://aclanthology.org/2022.lrec-1.27/
- https://scikit-learn.org/stable/modules/feature_extraction.html
- https://www.nltk.org/
