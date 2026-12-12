# ROTA — Rio de Janeiro

Aplicativo independente para visualizar posições GPS dos ônibus e BRT do Rio de Janeiro.

## Experiência

- Interface mobile first, com mapa como área principal.
- Busca por número de linha ou veículo.
- Visualizações de veículos no mapa, próximos, favoritos e linhas.
- Painel inferior expansível no celular.
- Favoritos salvos localmente no navegador.
- Localização do usuário, mediante permissão.
- Atualização automática dos dados a cada 60 segundos.
- PWA instalável, com manifesto e cache básico da estrutura do aplicativo.

## Estrutura

- `index.html`: interface, mapa Leaflet, pesquisa, favoritos e interações.
- `functions/api/sppo.js`: Cloudflare Pages Function que consulta a API de GPS no servidor.
- `manifest.webmanifest`: identificação e configurações de instalação do PWA.
- `sw.js`: cache básico da interface; a API e os tiles do mapa continuam dependendo de conexão.
- `icon.svg`: ícone do ROTA.

## Publicação no Cloudflare Pages

O projeto usa Cloudflare Pages conectado ao GitHub.

- Repositório: `git2n/git2n`
- Branch de produção: `rota-app`
- Root directory: `rota`
- Framework preset: `None`
- Build command: `exit 0`
- Build output directory: `.`

Cada commit enviado à branch `rota-app` inicia uma nova publicação automática no Cloudflare Pages.

## Instalar no celular

- **Android (Chrome):** abra o endereço do ROTA, toque no menu do navegador e escolha “Instalar app” ou “Adicionar à tela inicial”, se disponível.
- **iPhone (Safari):** abra o endereço, toque em Compartilhar e escolha “Adicionar à Tela de Início”.

O ROTA pode manter a estrutura da interface em cache, mas a posição dos ônibus e os mapas dependem de conexão com a internet.

## Fonte e limitações dos dados

A aplicação consulta a API pública de geolocalização usada pelo painel da SMTR: `https://its.mobilidade.rio/v1/geolocalizacao/veiculos`.

A função consulta posições por minuto UTC, pagina os resultados e consolida a posição mais recente de cada veículo. A aplicação não consulta a API ao abrir: os dados são carregados somente quando a pessoa pesquisa uma linha ou um veículo. A busca consulta o último minuto fechado e, enquanto houver uma pesquisa ativa, atualiza os resultados a cada 60 segundos. O navegador mantém a última posição conhecida por até cinco minutos.

A API pública pode ficar indisponível, responder parcialmente ou mudar. O ROTA mostra posições, velocidade e horário reportados pela fonte; não calcula previsão oficial de chegada e não tem vínculo com a Prefeitura.

O mapa usa Leaflet e OpenStreetMap. Mantenha a atribuição aos colaboradores do OpenStreetMap e respeite a política de uso dos tiles.
