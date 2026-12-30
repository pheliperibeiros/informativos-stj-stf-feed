# Informativos STJ e STF — site PWA

Site estático, instalável como PWA, do feed social de jurisprudência.
Sem backend e sem segredos: posts são dados versionados em
`data/posts.json` e mídias em `media/`.

## Estrutura

- `index.html`, `styles.css`, `app.js` — feed modo claro, filtros por
  fonte, busca, cards com vídeo quando houver, roteiro em beats e
  detalhe (tese, caso, explicação, como cai em prova, fonte).
- `data/posts.json` — posts exportados do espaço, incluindo persona,
  roteiro, `audioEnvelope` e `phonemePlan` (forced alignment) quando
  acessíveis, para a futura camada de personagens no cliente.
- `media/` — MP4/poster dos cortes já produzidos localmente.
- `manifest.webmanifest`, `sw.js`, `icons/` — PWA instalável e cache
  offline do app shell e dos dados.
- `netlify.toml` — publish da raiz e cache de dados/mídias.

## Conectar ao Netlify (passo do dono)

1. Subir esta pasta `site/` para o repositório público no GitHub
   (na raiz ou mantendo a pasta, ajustando o publish abaixo).
2. No Netlify: **Add new site → Import an existing project → GitHub**,
   escolher o repositório.
3. Build command: nenhum (site estático). Publish directory: a pasta
   que contém `index.html` (`.` se `site/` for a raiz do repo, ou
   `site` se ela ficar como subpasta).
4. Deploy. O Netlify gera a URL; nenhum endereço é presumido aqui.
5. No celular, abrir a URL e usar **Adicionar à tela de início**
   para instalar o PWA. Amigos sem Muse acessam pelo mesmo link.

## Como o Muse publica posts novos

1. Produz o corte pelo plano/skill existentes (roteiro único,
   narração, forced alignment, QA 20–60s).
2. Adiciona o post em `data/posts.json` (mesmo esquema dos atuais,
   deduplicando por processo/informativo) e a mídia em `media/`.
3. Faz push no GitHub. O Netlify detecta o push e republica sozinho.
4. Sem tokens no repositório: acesso é pela integração GitHub já
   autorizada e pela conexão Netlify↔GitHub feita pelo dono.

## Limitações desta versão inicial

- Personagens 3D/vetoriais animados no cliente (TalkingHead/whiteboard)
  ainda não foram portados: o código do espaço roda no runtime de
  artefatos e não é acessível como arquivos. Os dados necessários
  (persona, roteiro, envelope, plano fonético) já vão no JSON e os
  vídeos atuais carregam a placa com a narração.
- Só os cortes com MP4 local entraram em `media/`; demais posts são
  cards completos de texto/roteiro.
- Salvar posts é local ao espaço original; aqui ainda não há contas.
