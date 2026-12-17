# Orbit Live
Aplicação web responsiva e instalável (PWA) para explorar transmissões públicas de TV, rádio e webcams.

## Desenvolvimento
```bash
npm install
npm run dev
```
## Build
```bash
npm run build
npm run preview
```

## Implementado
- Interface responsiva e navegação TV / Rádio / Webcams.
- Globo 3D Three.js com rotação por arraste e atalhos de países.
- Catálogo de TV via API pública IPTV-org.
- Busca, filtros por país/categoria e favoritos locais.
- Player HTML5 com HLS.js.
- Manifest e Service Worker via Vite PWA.

## Pendências
- Catálogos de rádio e webcams com fontes e direitos verificados.
- Seleção geográfica real no globo (os marcadores atuais são ilustrativos).
- Testes E2E, auditoria de acessibilidade e compatibilidade CORS/referrer.
- Ícones raster em resoluções específicas e teste de instalação em iOS/Android.

A listagem em um diretório comunitário não garante autorização irrestrita de distribuição. Validar direitos e termos da origem antes da publicação.