# Informativos STJ e STF — feed de explicadores baratos

Projeto de feed social de jurisprudência (Informativos do STJ e do STF)
com apresentadores fictícios animados no cliente. Este repositório público
guarda a **produção** (plano, scripts e skill), compartilhada para a
comunidade avaliar, criticar e sugerir otimizações — especialmente de
lipsync, iluminação, textura de cabelo e custo de renderização/carregamento
em celular.

Contribuições e comentários são bem-vindos via issues. Ainda não há licença
definida para este repositório.

## O que está aqui

- `producao/PLANO.md` — plano completo de produção: formatos, cotas de custo,
  personagens, lipsync, iluminação, otimizações de modelo e decisões tomadas.
- `producao/render_cortes.py` — montador dos cortes: recebe um manifesto JSON
  pequeno, corta o áudio da narração, monta as placas, normaliza e encoda
  leve para celular (360x640, H.264, AAC mono, faststart), com QA por ffprobe.
- `producao/banco.py` — banco de imagens etiquetado por conceito: toda imagem
  gerada é depositada uma vez e reaproveitada, nada é gerado duas vezes.
- `skill/SKILL.md` e `skill/skill.yaml` — skill reutilizável de produção
  barata de feed explicador (regras de formato, custo e qualidade).

## O que NÃO está aqui (de propósito)

- **Código do espaço web** (o app do feed): ele roda no runtime de artefatos
  do Muse e não é acessível como arquivos locais para versionar aqui. O
  comportamento dele está descrito no `PLANO.md`.
- Modelos 3D (GLB), áudios, vídeos gerados e banco de imagens: pesados e
  regeneráveis a partir do plano.
- Estado pessoal, notas, credenciais e qualquer segredo.

## Arquitetura em resumo

1. **Coleta**: julgados dos informativos oficiais e das aulas do cronograma
   viram cards deduplicados por chave (`STJ|PROCESSO|NNNN` / `STF|...`).
2. **Roteiro único**: cada corte nasce como bloco autossuficiente de 55–140
   palavras (20–60s), gancho nos primeiros 5 segundos, tese e "como cai em
   prova". O bloco é o roteiro do vídeo; não há segundo texto.
3. **Narração reaproveitada**: cortes saem do áudio semanal aprovado ou de
   gravação curta da voz própria do personagem. Voz sempre casada com o
   gênero do personagem; o sistema recusa persona contraditória.
4. **Montagem por manifesto**: `render_cortes.py` faz o lote inteiro com um
   comando, pescando imagens do banco por conceito, estilo visual girando
   sozinho. QA automático; corte fora de 20–60s não publica.
5. **Cliente compõe a cena**: o MP4 carrega a placa; o personagem (3D
   TalkingHead ou vetorial whiteboard) é animado no cliente sobre a narração.

## Personagens

| Personagem | Tecnologia | Voz | Cenário | Persona |
|---|---|---|---|---|
| Marina | 3D Avaturn | feminina de quarta | biblioteca realista | apresentadora |
| Thiago | 3D AvatarSDK | masculina de quarta | estúdio YouTuber | apresentador |
| Lívia | vetorial whiteboard | feminina de quarta | quadro branco | apresentadora |
| Caio | vetorial whiteboard | masculina de quarta | quadro branco | apresentador |
| Malu | 3D AvatarSDK | feminina própria | estúdio de podcast | irreverente |
| João | 3D Avaturn/AvatarSDK | masculina própria calma | escritório azul-marinho | profissional |
| Paulo | 3D AvatarSDK | masculina jovem própria | escritório claro | direto e didático |
| Julia | 3D | feminina própria | realista | apresentadora |

Regras comuns: cílios desativados, cabeça inteira com folga, card do trecho
na base sem cobrir o rosto, olhar travado no centro da câmera
(`avatarIdleEyeContact`/`avatarSpeakingEyeContact` em 1, movimento de cabeça
reduzido, pose frontal travada, íris recentralizada), formato fixo por post,
sem alternador para o usuário.

## Lipsync

Três camadas, custo marginal ~zero:

1. **Fonética PT-BR**: roteiro tokenizado em sons (dígrafos, u mudo, nasais,
   ditongos, tônica, pausas de pontuação), cada som com duração e boca.
2. **Envelope da voz real**: RMS da narração a cada 40 ms (~400 bytes por
   vídeo); abertura modulada pela energia real, fecha nas pausas verdadeiras.
3. **Boca paramétrica contínua** com coarticulação, avanço de ~70 ms e
   suavização ataque rápido/fechamento lento.

Evolução aprovada em teste A/B: **forced alignment local** com roteiro
conhecido (programação dinâmica espectral, zero tokens, zero custo em
runtime) alinhando fonema a fonema ao áudio real, aplicado a todos os posts
com apresentador. Modelos só com morphs ARKit (sem `viseme_*`) ganham os 15
visemas sintetizados na carga como misturas dos morphs ARKit.

Limite conhecido: alinhador espectral local não é modelo acústico treinado
(sem MFA/wav2vec); a sincronia é muito boa, não perfeita em todo fonema.

## Iluminação e cabelo

- Três luzes explícitas equilibradas (ambiente, direta, spot), sem mapa de
  ambiente (estourava no celular) e sem sombras: custo de render inalterado.
  Configuração literal com ambiente zerado rende silhueta; a intenção
  (ambiente baixo, modelagem direcional, rim azulado) foi mantida com
  intensidades ajustadas e rostos clareados.
- Hair cards: dois lados, `alphaTest` 0,35, escrita de profundidade,
  roughness ~0,55 para brilho de fio, textura com alfa completo (sem
  quantização de paleta, que posterizava a transparência e estilhaçava).

## Otimização de modelo (busto)

Como o enquadramento mostra só o busto, a parte abaixo do quadro pode ser
removida ou reduzida (geometria e texturas), mantendo alta qualidade em
rosto, cabelo e tronco visível. Cuidados: não quebrar skinning, morphs,
visemas nem roupa visível; preservar texturas com alfa e pesos originais ao
aliviar o GLB. Ganhos e limites detalhados no `PLANO.md`.

## Cotas de custo

- Apresentador barato (3D ou whiteboard): 3–5/semana, 20–60s.
- Faceless motion: 2–4/semana, 20–60s, narração natural aprovada.
- POV realista gerado (caro): 8–12s, no máximo 1/mês.
- Ilustração nova: no máximo 1/mês, sempre depositada no banco.
- Nada é gerado duas vezes; conferência é automática (ffprobe), não ouvindo
  cada vídeo.

## Limites e próximos pontos de análise

- Código do app não versionado aqui (ver acima).
- Qualidade final de olhar, luz e lipsync só se confirma no aparelho real
  (celular e desktop), não no teste interno.
- Possíveis otimizações: forced alignment com modelo acústico, LOD por
  distância, compressão de textura com alfa, pré-carga seletiva de modelos.
