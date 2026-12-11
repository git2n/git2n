# ROTA — Rio de Janeiro

Aplicativo independente para visualizar posições GPS dos ônibus e BRT do Rio de Janeiro.

## O que mudou nesta versão

- O mapa deixou de depender dos tiles CARTO que exibiam `API KEY REQUIRED`. Agora utiliza OpenStreetMap com tratamento visual escuro por CSS.
- O navegador não consulta mais diretamente a API da Prefeitura.
- A integração usa a API de geolocalização usada no código público do painel oficial da SMTR: `https://its.mobilidade.rio/v1/geolocalizacao/veiculos`.
- A consulta respeita o contrato documentado pelo próprio painel: `limit=5000`, `minuto_utc` (um minuto por chamada) e paginação por `next_cursor`.
- A primeira carga consulta os cinco minutos fechados mais recentes; as atualizações seguintes consultam apenas o último minuto fechado.
- Os campos lidos seguem o payload atual do painel oficial: `id_veiculo`, `servico`, `latitude`, `longitude`, `datetime`, `velocidade`, `modo` e `sistema`.
- O app mantém a última posição conhecida por até cinco minutos, evitando que os veículos desapareçam do mapa por uma única atualização incompleta.

## Estrutura

- `index.html`: interface responsiva, mapa Leaflet, pesquisa e favoritos.
- `functions/api/sppo.js`: Cloudflare Pages Function que consulta a API de GPS no servidor e publica uma resposta same-origin em `/api/sppo`.

## Publicação recomendada

O repositório GitHub pode ser usado para versionar o código. Para executar a função intermediária sem manter um servidor próprio, publique com **Cloudflare Pages** conectado ao GitHub.

1. Envie o conteúdo desta pasta para a raiz de um repositório (ou configure `rota-build` como diretório raiz, conforme sua organização).
2. No Cloudflare, abra **Workers & Pages → Create → Pages → Connect to Git**.
3. Autorize o GitHub e selecione o repositório.
4. Framework preset: **None**.
5. Build command: deixe vazio.
6. Build output directory: `.` (se o diretório raiz escolhido for a pasta que contém `index.html`).
7. Faça o deploy. O Cloudflare Pages reconhece a pasta `functions/api` e disponibiliza a função em `/api/sppo`.
8. Abra o endereço `.pages.dev`. A função também pode ser testada diretamente em `/api/sppo?initial=1`; ela deve responder com JSON.

## Rodar localmente

A função Pages não funciona abrindo `index.html` com `file://`. Para testar a aplicação completa localmente, use Wrangler:

```bash
npm install -D wrangler
npx wrangler pages dev .
```

Execute o comando na pasta que contém `index.html` e `functions/`.

## Fonte e limitações

O contrato usado para consumir o feed foi conferido no código público do painel de monitoramento da Secretaria Municipal de Transportes do Rio de Janeiro (`RJ-SMTR/app-monitoramento-realtime`, arquivo `src/hooks/getGPS.jsx`).

A API pública pode ficar indisponível, responder parcialmente ou mudar novamente. Este aplicativo não gera previsão de chegada: mostra posição, velocidade e horário reportados pela fonte. Não tem vínculo com a Prefeitura.

O mapa utiliza OpenStreetMap; mantenha a atribuição exibida no rodapé do mapa e respeite a política de uso dos tiles.