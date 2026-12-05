# Revisão técnica de encerramento

## Verificado no pacote recebido
- 36 entradas no ZIP; nove gráficos e onze CSV agregados, código Python, testes, requirements e .gitignore.
- Compilação sintática dos módulos e testes: aprovada. 12 testes de governança aprovados com salt sintético de 64 caracteres.
- Evolução mensal: 977 OLX + 1.173 Mercado Digital = 2.150. Métricas do CSV consistentes com a matriz e o terminal.
- Credenciais recuperadas de variáveis de ambiente nos scripts de coleta; não incluir arquivos de ambiente no commit.
- O ZIP não contém bases individuais, de modo que não foi possível repetir a coleta, inferência ou validar individualmente os rótulos e a sanitização.

## Limitações e decisões
- Preservar a execução histórica, sem reprocessar dados ou alterar a metodologia retroativamente.
- URLs sem protocolo podem permanecer; não divulgar textos. Uma correção futura exige reprocessamento e novos indicadores. Regex não garante anonimização total.
- O coletor usa API autenticada e pausa de 3 segundos; captura exceções genericamente e não registra o código HTTP específico. O robots.txt não tem evidência prévia; tentativa retrospectiva nos três hosts não retornou conteúdo acessível. Não afirmar conformidade integral.
- Referência de sentimento sugerida por IA, revisão humana não comprovada. Concordância de 75% não é acurácia independente. A classe positiva tem recall de 10%.
- As buscas por termos e ordenação recente enviesam a amostra; idioma não comprova localização brasileira. Não representar não usuários com dados de redes sociais.
- Dependências não versionadas; registrar pip freeze do ambiente original, se disponível. O código exploratório de YouTube não gera os resultados do estudo.

## Checklist antes da submissão
1. Revisar capa, gráficos, limitações e apêndice do PDF.
2. Copiar README.md para a raiz do repositório. Opcional: incluir esta revisão em docs/revisao_tecnica.md.
3. Executar os testes e verificar git status e git diff --cached; não versionar dados, saídas individuais, segredos ou ZIP de trabalho.
4. Fazer commit e push somente dos arquivos de código e documentação revisados.
5. Conferir o envio de um único PDF no ambiente virtual da disciplina. Não enviar dados pessoais de terceiros.
