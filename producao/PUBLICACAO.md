# Publicação Instajur

Atualizar o site é só encaminhar o necessário: um post novo = dados + mídia.

## Estrutura
- Código e dados: GitHub `pheliperibeiros/informativos-stj-stf-feed`, pasta `site/` (index, app, presenter, styles, PWA, `data/posts.json`).
- Mídias e modelos: Supabase bucket público `media` (`media/` vídeos e posters, `icons/`, `models/` GLB do elenco 3D).
- Hospedagem: Netlify conectado ao GitHub; push na `main` republica https://instajur.netlify.app sozinho.
- Elenco: João, Paulo, Julia e Malu em 3D animado no cliente (three.js, morphs ARKit, lipsync pelo `phonemePlan`); Lívia e Caio whiteboard vetorial; Marina e Thiago em vídeo até os modelos GLB serem enviados.
- Formatos: clássico, carrossel/slides, reel/POV, motion/faceless, whiteboard e 3D, com filtro por formato, busca e salvados locais.

## Post novo
1. Produzir narração e corte; gerar `phonemePlan` por forced alignment e `audioEnvelope`.
2. Subir vídeo/poster ao Supabase: `python3 ~/workspace/custom-connectors/custom.supabase-instajur/bin/storage.py upload <arquivo> media/<nome>`.
3. Adicionar o post ao topo de `site/data/posts.json` com persona, roteiro em beats, slides, tese, caso, prova, fonte, `videoUrl`/`posterUrl` públicos.
4. Push dos arquivos textuais ao GitHub; conferir o Netlify.
5. Regras: voz e personagem do mesmo gênero; cílios removidos; olhar na câmera; iluminação por plataforma; nada duplicado.
