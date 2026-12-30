# Plano de produção — mistura de vídeos caros e baratos (feed de Informativos)

A ideia (29/12/2026): **mesclar vídeos caros com baratos**. O caro é
curto e raro; o barato é longo e é o volume. E tudo que é gerado uma
vez vira matéria-prima guardada para as produções seguintes custarem
quase nada. Regra central: **nada é gerado duas vezes**.

## Correção (29/12/2026, noite): sem boneco de boca — "Marina explica"

O Phelipe viu a primeira leva do POV econômico e rejeitou: **"Ficou
horrível. Repense isso."** E tinha razão: animar a boca de um retrato
pintado parado (patch esticado + elipse escura a 12 fps) é boneco, não
POV. Rosto falando de verdade só existe em vídeo gerado — que é o caro.
Não há meio-termo local que não pareça marionete.

**Formato novo, barato e honesto — "Marina explica":** ela é a
apresentadora, como num quadro de jornal. Selo circular com o rosto
dela + tarja "MARINA EXPLICA · apresentadora do feed" sobre a ilustração
do banco, que muda a cada cena com zoom lento (o motor do faceless
aprovado), palavra-chave no gancho, legenda do beat e a voz dela do
corte de quarta. Nada finge sincronia labial. Custo e cotas iguais aos
do antigo POV barato (20–60s, 3–5/semana, zero geração nova); o que
muda é a promessa: presença e identidade da apresentadora, não uma
pessoa falando para a câmera. Quem entrega rosto falando continua
sendo só o POV realista gerado, curto e raro (8–12s, ≤1/mês).

Os 3 vídeos da leva rejeitada (custas, reconhecimento por foto, bem de
família) foram remontados nesse formato com a mesma narração aprovada
e entraram no feed como `marina-explica-*` (migration 0009); os
arquivos `pov-marina-*` foram apagados. No manifesto, o tipo é
`"apresenta"` (`"pov"` virou alias antigo e monta o mesmo formato —
nunca o boneco). Publicação segue pela action `attachPovVideo` (nome
legado). Rótulo no feed: "Marina explica", não "POV · Marina".

## A personagem: Marina, a cara do feed (29/12/2026) — formato corrigido acima

Pedido do Phelipe: gerar um personagem, um rosto que seja a cara
principal do feed, com boa parte dos POV nesse rosto e **mais POV por
semana sem comprometer os tokens**. A Marina — que já era uma das
vozes de quarta — ganhou rosto: **uma única imagem gerada**
(`client/src/assets/personagem-marina.webp`, depositada no banco como
`personagem-8f9cd4eb`, com `--tem-rosto`). Cada vídeo novo usa essa imagem como assinatura de apresentadora
(`render_cortes.py`, corte com `"tipo": "apresenta"`): selo + tarja,
ilustração do banco mudando a cada cena, legenda do beat e
palavra-chave no gancho. Sem boca animada (ver correção acima). Zero geração nova por vídeo — por isso cabem 3–5 POV/semana.
Primeira leva (29/12/2026): os 3 faceless narrados pela Marina
(custas, reconhecimento por foto, bem de família) remontados como 'Marina
explica' com a mesma narração aprovada; os 3 do Muse seguem faceless.

## As três faixas

| | Barato com apresentadora — Marina explica | Barato sem rosto — faceless | Caro — POV realista gerado |
|---|---|---|---|
| Duração | **20–60s** | **20–60s** | **8–12s** (curto de propósito) |
| Roteiro | 55–140 palavras, bloco de corte de quarta | idem | 25–35 palavras, 4 beats |
| Frequência | **3–5/semana** (a cara do feed) | **2–4/semana** | no máximo **1/mês**, parte narrável excepcional |
| Narração | corte de quarta com a voz da Marina | corte de quarta (Muse/Marina) | voz do vídeo gerado (roteiro simples) |
| Imagem | selo/tarja da Marina + ilustração do banco por cena | ilustração do banco por cena | gerada com o vídeo; poster/frames vão para o banco |
| Montagem | `render_cortes.py` `"tipo": "apresenta"`, mesmo manifesto do faceless | `render_cortes.py`, modelo fixo, 1 comando por lote | geração do modelo de vídeo (etapa cara) |
| Publicação | action `attachPovVideo` | action `attachMotionVideo` | entra como asset do espaço |
| QA | ffprobe no script: 360×640, áudio, < 3,5 MB e **20–60s** | idem | conferir duração 8–12s antes de publicar |

No feed, a mistura reserva 3 espaços de POV e 3 de faceless a cada 12
posts, e o selo mostra o tipo e a duração (`Marina explica · 0:24`,
`Faceless · 0:42`, `POV · 0:10`).

## Banco de matérias-primas (imagens)

`~/workspace/informativos-stj-stf/banco-imagens/` (`imagens/` +
`index.json`), operado por `producao/banco.py`:

- **Toda imagem gerada para o feed é depositada** uma vez, etiquetada
  por `conceito` (prisao, tributo, heranca, familia, prova, prazo…)
  e `categoria` (ramo), com origem e descrição:
  `python3 banco.py add FOTO --conceito X --categoria Y --origem gerada --descricao "..."`
- Imagem nova entra **limpa** (sem texto embutido). Frame/poster de
  POV entra com `tem_rosto`; frame de faceless, com `tem_texto` — os
  dois ficam guardados (poster/capa), mas não entram como ilustração
  de faceless.
- O `render_cortes.py` pesca por cena: conceito do beat > categoria >
  qualquer, **menos usadas primeiro**, sem repetir a cena anterior, e
  registra cada uso no índice. Os ids usados voltam na linha de QA e
  são publicados junto no `attachMotionVideo` (`imagensBanco`).
- `banco.py harvest` colhe o que já existe no espaço (ilustrações por
  ramo + recortes, posters e frames dos vídeos) — idempotente, dedupe
  por sha256. Semeado em 29/12/2026: 80 imagens, 40 limpas p/ faceless.
- `banco.py stats` mostra o tamanho do banco e os conceitos cobertos.
  Conceito recorrente sem arte limpa = candidato à ilustração nova do
  mês (teto: 1/mês), que nasce já depositada e etiquetada.

Assim o banco **enriquece sozinho**: cada POV caro deposita poster e
frames, cada ilustração nova entra etiquetada, e cada produção barata
gira o acervo em vez de repetir a mesma arte.

## Onde o token ia embora (e o que muda)

| Etapa | Jeito caro | Jeito barato (aplicado) |
|---|---|---|
| Roteiro do vídeo | Escrever texto novo por post | O bloco de corte já nasce dentro do roteiro do episódio de quarta; o roteiro do vídeo é esse mesmo texto, dividido em beats |
| Narração | Gerar voz nova (modelo de vídeo truncava a pronúncia) | Corte do áudio do episódio (vozes Muse/Marina, já aprovadas); só regrava o bloco se o corte sair sujo |
| Ilustração | Gerar imagem nova por vídeo/beat | Banco de imagens etiquetado por conceito; cena nova a cada ~6s pescando do banco + véu de cor do estilo |
| Montagem | Agente escrevendo ffmpeg/filtros a cada semana | `render_cortes.py`: modelo fixo, o agente só escreve um manifesto JSON pequeno e chama 1 comando para o lote inteiro |
| Estilo visual | Agente decidindo caso a caso | Rotação automática neon→editorial→pop→noir→blueprint→warm por semana ISO + posição no lote |
| Conferência | Ouvir/ver cada vídeo (tokens de mídia) | QA por ffprobe no próprio script (inclui a faixa 20–60s); saída de 1 linha JSON por corte |
| Material da coleta do feed | Gancho+roteiro+slides escritos para **todos** os itens | Só para até 6 candidatos a vídeo/carrossel; o resto o app deriva dos campos longos |
| Vídeo com a Marina | Vídeo gerado por post é a etapa mais cara; boca animada em foto é boneco (rejeitado) | Rosto gerado 1 vez como assinatura de apresentadora sobre o corte de quarta (3–5/semana); rosto falando só no POV realista gerado, 1/mês, curto |

## Fluxo de quarta (já aplicado na rotina)

1. Roteiro do episódio já traz 5–8 blocos de corte autossuficientes
   (3–5 de apresentador, alternando voz feminina/Marina e masculina/Rafael, + 2–4 para faceless)
   (gancho ≤5s, caso, tese, prova; frases curtas, números como se fala),
   cada um dimensionado para **20–60s** de narração (55–140 palavras).
2. Episódio gerado uma vez, como sempre.
3. O agente localiza cada bloco (tempos da transcrição) e escreve **um**
   manifesto: por corte, `tipo` (`"apresenta"` para os blocos de
   apresentador, com `apresentador`: `"marina"`|`"rafael"` combinando
   com a voz que narra; `"faceless"` para os demais), slug, categoria,
   palavra-chave, episódio+início+fim, beats com `conceito` (etiqueta
   do banco: familia, imovel, prova-foto, custas, prisao, tributo,
   prazo, trabalho, heranca, decisao, estudo-prova, administracao) por
   beat — é o conceito que escolhe a imagem relacionada de fundo.
   Não corta áudio na mão, não gera imagem, não gera voz — os dois
   personagens vetoriais já existem e são reaproveitados.
4. `python3 ~/workspace/informativos-stj-stf/producao/render_cortes.py manifesto.json`
   corta, pesca as imagens do banco cena a cena, monta, normaliza o
   áudio (-16 LUFS), encoda leve p/ iPhone (360×640, ~320k, AAC mono,
   faststart), registra os usos no banco e roda o QA do lote inteiro.
5. Publica cada corte com `attachPovVideo` (apresentador, persona da
   linha de QA — "Marina, a apresentadora do feed (personagem
   fictício) · voz feminina de quarta" ou "Rafael, o apresentador do
   feed (personagem fictício) · voz masculina de quarta", conforme a
   voz; a action recusa persona sem Marina/Rafael) ou
   `attachMotionVideo` (faceless), com dedupeKey do card,
   `duracaoSegundos`, `imagensBanco` e — nos cortes de apresentador —
   `envelopeAudio` da linha de QA, verbatim (é o envelope de volume da
   narração que sincroniza a boca dela com as pausas reais; sem ele o
   lipsync cai p/ só-roteiro). Se o card ainda
   não existir (coleta das 8h), tenta de novo na mesma manhã.
6. Se algum POV caro for gerado no mês (curto, 8–12s), poster e
   frames dele são depositados no banco (`banco.py add ... --tem-rosto`)
   ou colhidos com `banco.py harvest` depois que ele entrar no espaço.
7. Entrega menciona quantos cortes entraram, em 1–2 linhas.

## Tetos (não furar sem o Phelipe pedir)

- 'Marina/Rafael explica' barato: 3–5/semana alternando as vozes,
  20–60s, **zero** geração nova (personagens vetoriais desenhados uma
  vez; nunca animar a boca de foto, nunca personagem que não combina
  com a voz).
- Faceless barato: 2–4/semana, 20–60s, **zero** geração nova.
- POV realista caro: no máximo 1/mês, 8–12s, parte excepcional.
- Ilustração nova: só se um conceito recorrente não tiver arte limpa no
  banco; no máximo 1 por mês, depositada etiquetada antes do uso.
- Regravação de bloco: só se o corte do episódio sair truncado.
- Se algo falhar, publica o que deu e avisa — não entra em loop de
  regeneração (é aí que o token vaza).

## Custo marginal por vídeo barato (Marina explica ou faceless)

Quase só o manifesto (poucas centenas de tokens de texto) + CPU local de
montagem. Roteiro, narração e ilustração já foram pagos pelo episódio e
pelo banco. Testado em 29/12/2026: corte de 27,4s montado com 7 cenas
pescadas do banco, QA ok; corte de 17,8s reprovado no QA por estar fora
da faixa 20–60s.

## Atualização (29/12/2026, noite): Marina VETORIAL animada no cliente

Proposta do Phelipe adotada: personagem ilustrada em camadas SVG
(corpo, cabeça, olhos, 6 bocas-visema, braços) controlada por
HTML/CSS/JS no próprio app (`client/src/MarinaPresenter.tsx`), motor
do navegador com easing cubic-bezier, piscadas, respiração, gestos por
beat e visemas no ritmo do roteiro (texto exato + tempos dos beats —
sem Edge-TTS: a narração continua sendo a voz de quarta aprovada).
Melhor que gravar em MP4: zero render, zero token, nítida em qualquer
tamanho. O `render_cortes.py` tipo `"apresenta"` agora monta só a
**placa limpa** (ilustração do banco por cena + legenda estreita à
esquerda, SEM selo/tarja no arquivo); o app desenha a Marina por cima,
sincronizada com o relógio do vídeo. Os 3 vídeos existentes foram
remontados assim com a mesma narração. Boca animada em foto continua
proibida (boneco rejeitado); rosto realista falando, só no POV caro.

## Lipsync melhorado sem custo (29/12/2026, noite)

Pergunta do Phelipe: melhorar o lipsync sem abrir mão da economia.
Sim — três camadas, nenhuma gera nada:

1. **Fonética PT-BR no cliente**: o roteiro é tokenizado em sons
   (dígrafos ch/lh/nh, u mudo em que/gui, vogais nasais e -m/-n final,
   ditongos, c/g suave, vogal tônica e alongamento de fim de frase,
   pausas de pontuação com peso), cada som com duração e formato de
   boca próprios — não é mais contagem de caracteres.
2. **Envelope da voz real**: o `render_cortes.py` calcula o RMS da
   narração final a cada 40ms e emite `envelopeAudio` (~400 bytes,
   base64) no JSON do corte "apresenta"; quem publica passa verbatim
   p/ `attachPovVideo` (coluna `audio_envelope`). No cliente, o tempo
   do roteiro é deformado p/ os trechos falados de cada beat e a
   abertura da boca é modulada pela energia real: fecha nas pausas de
   verdade, abre mais nas vogais fortes. Sem rotear o áudio no
   navegador (WebAudio poderia silenciar o vídeo no webview do
   iPhone) e sem transcrição/forced-alignment pago.
3. **Boca paramétrica contínua** (abertura/largura/arredondamento/
   dentes/pressão labial) com coarticulação (prepara o próximo som
   antes de o atual acabar), avanço de ~70ms sobre o áudio e
   suavização ataque rápido/fechamento lento — acabou a troca seca
   entre 6 visemas. Atualização por refs no rAF: sem re-render do
   React a cada frame.

Os 3 vídeos existentes ganharam envelope retroativo (migração 0010,
calculado dos MP4 atuais). Custo marginal: zero token, zero geração,
~400 bytes por vídeo.

## Dois apresentadores + enquadramento de cena (29/12/2026, noite)

Correções do Phelipe sobre a Marina vetorial: (1) "a voz atual é
masculina" — a primeira leva saiu com voz masculina sob a personagem
feminina. Nasceu o segundo personagem, **Rafael** (cabelo curto, barba,
terno com gravata dourada), no mesmo motor SVG/lipsync; os dois ficam
e **o sistema usa o personagem que se adequa à voz**, escolhido pela
persona do item (Marina = voz feminina, Rafael = voz masculina; a
`attachPovVideo` recusa persona sem um dos dois). Os 3 vídeos atuais
passaram para o Rafael (arquivos `rafael-explica-*`, migração 0011).
(2) Enquadramento: a personagem estava "solta no meio do vídeo" e o
fundo era slide (ilustração em cima, painel de texto embaixo). Agora
o cliente compõe a **cena**: imagem relacionada ao tema em tela cheia
trocando a cada beat pelo conceito (`cena` do beat; sem ela, palavra-
chave do texto falado; 12 ilustrações de conceito novas no mesmo
estilo duotone, depositadas no banco: familia, imovel, prova-foto,
custas, prisao, tributo, prazo, trabalho, heranca, decisao,
estudo-prova, administracao), legenda em painel de fala à esquerda e
o apresentador **ancorado no chão da cena**, embaixo à direita. O
`render_cortes.py` monta a placa no mesmo enquadramento (tela cheia +
chão + painel de fala) e emite `apresentador`/`persona` na linha de
QA a partir do campo `apresentador` do manifesto. Custo marginal
continua zero geração por vídeo.

## Malu — quinto perfil (29/12/2026, noite)

Pedido do Phelipe: "mais um perfil, com o avatar MPFB, chamada Malu. De
persona mais irreverente, o ambiente é estúdio de podcast."

- **Avatar**: MPFB do repositório TalkingHead (CC0), preset do
  siteconfig (body F, mood happy, dynamic bones do rabo de cavalo),
  aliviado de 36,8 MB para 4,3 MB na mesma passada dos outros
  (normais de morph fora, deltas <0,7 mm esparsificados, pesos uint8
  somando 255, normais int8, UV uint16, texturas 1024/512 com alfa
  em PNG — cabelo/olho — e opacas em JPEG; cílios ocultos no cliente
  como nos demais, morphs mantidos com deltas simbólicos).
  Arquivo: `client/src/assets/avatar-malu-3d.glb`.
- **Cenário**: estúdio de podcast fotorrealista gerado uma vez
  (`cenario-podcast.webp`): parede ripada acústica, LED
  magenta/violeta, microfones broadcast nas bordas, centro e chão
  livres; card do beat embaixo com destaque magenta, sem cobrir o
  rosto. Selo "Malu explica · Podcast".
- **Persona e voz**: irreverente no tom (gancho provocativo,
  linguagem direta e coloquial, humor leve), nunca no conteúdo —
  tese exata, sem zombar de vítima. Voz feminina **própria** e
  animada (catálogo, escolhida em 29/12/2026:
  `avocado_v2:vdc_2783_pt_br_7e560c84`, velocidade 102), gravada por
  post numa chamada curta de TTS — ela NÃO usa a voz feminina de
  quarta da Marina/Lívia, para os dois rostos 3D femininos não
  dividirem a mesma voz. Custo continua baixo: zero geração de
  vídeo/imagem, só a narração curta.
- **Cota**: 1–2 dos 3–5 posts de apresentador por semana, nos
  julgados que rendem o tom (passe livre que caiu, pegadinha
  absurda, regra que mudou). Sempre TalkingHead 3D, nunca
  whiteboard — a persona força a tecnologia no cliente.
- **Produção**: manifesto com `"apresentador": "malu"` (o
  render_cortes emite a persona exata "Malu, a apresentadora
  irreverente do feed (personagem fictício) · voz feminina própria
  · estúdio de podcast" + envelopeAudio); publicação pela
  attachPovVideo como os demais apresentadores. Roteiro 55–140
  palavras, beats com `ate` preciso, números como se fala.
- **Estreia**: ADPF 1.185/DF e 1.241/DF (fim da isenção de pena em
  crime patrimonial contra familiar) — "Roubar da própria família
  tinha passe livre. Tinha." — 36s, migração 0013, manifesto e
  narração em `cortes/2026-12-29-malu-estreia/`.

## Vozes trocadas na leva diária (30/12/2026) — ids canônicos

O Phelipe apontou: "Tem vídeo com voz feminina e personagem masculino
e vice-versa". Causa: a produção diária escolheu as vozes TTS pelos
rótulos do estado do podcast de quarta, que estão trocados em relação
ao gênero real — a voz rotulada "Marina" é a masculina. Os 5 posts de
apresentador da leva (STF 1205–1207; a Malu estava certa) saíram com
`avocado_v2:MAI_03_pt_br` (masculina no catálogo) sob Marina/Lívia e
`avocado_v2:vdc_11859_pt_br` (feminina) sob Thiago/Caio.

**Ids canônicos (conferidos no catálogo em 30/12/2026):**

- Voz **feminina** de quarta (Marina 3D / Lívia whiteboard):
  `avocado_v2:vdc_11859_pt_br`
- Voz **masculina** de quarta (Thiago 3D / Caio whiteboard):
  `avocado_v2:MAI_03_pt_br`
- Malu (voz própria): `avocado_v2:vdc_2783_pt_br_7e560c84`, vel. 102

Nunca escolher a voz pelo rótulo do apresentador do podcast. Correção
da leva: narrações regravadas com a voz do gênero certo
(`cortes/2026-12-30/corrigir_vozes.py`), MP4s remontados em
`cortes/2026-12-30-corrigidos/` e publicados como assets do cliente +
migração 0014 (video_key novo, video_blob_key limpo, persona/roteiro/
envelope novos). Endurecimento: `attachPovVideo` recusa persona
contraditória (nome de um gênero + voz do outro, ou as duas vozes) e
o cliente (`presenterOf`) dá precedência à frase "voz
feminina/masculina" sobre nomes e chaves legadas. A rotina diária
(`informativos-posts-diarios-madrugada`) ganhou os ids canônicos no
corpo.

## João — sexto perfil, modelo enviado pelo Phelipe (30/12/2026)

Pedido do Phelipe, com o arquivo do modelo: "Vamos criar um personagem
com esse modelo. Chamará João. Crie uma voz personalizada pra ele. Seu
fundo será um escritório realista."

- **Avatar**: modelo Avaturn enviado por ele (`model_0_39zd.glb`, terno
  azul-marinho, barba, morphs/visemas completos), aliviado de 13,3 MB
  para 2,8 MB na passada estabelecida da Marina (normais de morph fora,
  deltas <0,5 mm esparsificados, normais int8, UV uint16, mapas de cor
  1024px em JPEG, mapas de dados menores, texturas com alfa — cartões
  de cabelo e EyeAO — em PNG; nenhum morph podado). Pesos de skinning
  originais (float32) e joints preservados byte a byte, por pedido do
  Phelipe em 30/12/2026 — sem a quantização uint8 dos demais avatares.
  Arquivo: `client/src/assets/avatar-joao-3d.glb`. Cílios ocultos no
  cliente como nos demais, olhar travado na câmera, mesmo lipsync
  suave (visemas pt-BR + envelope da narração).
- **Cenário**: escritório jurídico fotorrealista gerado uma vez
  (`cenario-escritorio.webp`, depositado no banco como
  `escritorio-a5966caf`): parede azul-marinho, estantes de nogueira com
  livros de Direito, janela com cortina translúcida, luminária de
  latão, mesa/cadeira só nos cantos inferiores, centro e chão livres;
  card do beat embaixo com destaque azul claro, sem cobrir o rosto.
  Selo "João explica · Escritório".
- **Persona e voz**: direto e analítico, de quem explica do escritório
  (gancho claro, raciocínio em passos, consequência prática, pegadinha
  de prova), sem juridiquês e sem distorcer a tese. Voz masculina
  **própria**, calma, grave-média e profissional (catálogo, escolhida em
  30/12/2026: `avocado_v2:vdc_3756_pt_br_b85d2e43`, velocidade 98),
  gravada por post numa chamada curta de TTS — ele NÃO usa a voz
  masculina de quarta do Thiago/Caio
  (`avocado_v2:MAI_03_pt_br`), para os dois rostos 3D masculinos não
  dividirem a mesma voz. Custo continua baixo: zero geração de
  vídeo/imagem, só a narração curta.
- **Cota**: 1–2 dos 3–5 posts de apresentador por semana, sobretudo em
  tributário, administrativo, civil/empresarial e temas de consequência
  prática. Sempre TalkingHead 3D, nunca whiteboard — a persona força a
  tecnologia no cliente.
- **Produção**: manifesto com `"apresentador": "joao"` (o
  render_cortes emite a persona exata "João, o apresentador do
  escritório do feed (personagem fictício) · voz masculina própria ·
  escritório" + envelopeAudio); publicação pela attachPovVideo como os
  demais apresentadores (a action recusa João com voz feminina).
  Roteiro 55–140 palavras, beats com `ate` preciso, números como se
  fala.
- **Estreia**: ADI 7.945/ES (Informativo STF 1241/2026, benefício de
  ICMS da cesta básica só para produto local é inconstitucional) —
  "Benefício de ICMS só para produto daqui? O Supremo disse que isso
  não pode." — 38s, migração 0015, manifesto e narração em
  `cortes/2026-12-30-joao-estreia/`.

## Paulo — sétimo perfil, modelo AvatarSDK enviado pelo Phelipe (30/12/2026)

Pedido do Phelipe, com o arquivo do modelo (`Paulo_1_2ykj.glb`):
AvatarSDK, chamará Paulo, voz mais jovem, também com fundo de
escritório, fala mais direta mas didática. Depois ele lembrou:
remover os cílios do Paulo.

- **Avatar**: modelo AvatarSDK enviado por ele (barba, roupa escura,
  cabelo em cartões com alfa, morphs ARKit — sem morphs de visema; o
  TalkingHead sintetiza os viseme_* a partir do conjunto ARKit),
  aliviado de 14,8 MB para 4,9 MB na passada estabelecida do AvatarSDK
  (normais de morph fora, deltas <0,5 mm esparsificados, pesos uint8
  somando 255 conferidos contra o original, normais int8, UV uint16,
  mapas de cor 1024px em JPEG, mapas de dados menores, textura com
  alfa do cabelo em PNG; nenhum morph podado, cílios ocultos com
  deltas token como os da Malu). Arquivo:
  `client/src/assets/avatar-paulo-3d.glb`. **Cílios removidos da
  exibição** no cliente como nos demais avatares (mesh/material
  AvatarEyelashes com visible=false, nunca apagado do arquivo — os
  morphs de piscada ainda escrevem nele), olhar travado na câmera,
  mesmo lipsync suave (visemas pt-BR + envelope da narração), balanço
  da dupla do escritório em meia amplitude como o João.
- **Cenário**: escritório jurídico fotorrealista claro e moderno gerado
  uma vez (`cenario-escritorio-paulo.webp`, depositado no banco como
  `escritorio-7b268528`): parede verde-sálvia, estantes de carvalho
  claro com livros de Direito, janela com cortina translúcida,
  luminária de latão e cadeira só nos cantos inferiores, centro e chão
  livres; card do beat embaixo com destaque verde-menta, sem cobrir o
  rosto. Selo "Paulo explica · Escritório".
- **Persona e voz**: direto e didático, de quem explica do escritório
  (gancho claro, explicação passo a passo em linguagem simples, exemplo
  ou contraste quando ajudar, consequência prática e pegadinha de
  prova), sem juridiquês e sem distorcer a tese. Voz masculina jovem
  **própria**, média e relaxada (catálogo, escolhida em 30/12/2026:
  `avocado_v2:vdc_31875_pt_br_817fe4a1`, velocidade 104), gravada por
  post numa chamada curta de TTS — ele NÃO usa a voz masculina de
  quarta do Thiago/Caio (`avocado_v2:MAI_03_pt_br`) nem a voz calma do
  João, para os três rostos 3D masculinos não dividirem a mesma voz.
  Custo continua baixo: zero geração de vídeo/imagem, só a narração
  curta.
- **Cota**: 1–2 dos 3–5 posts de apresentador por semana (a dupla do
  escritório, João+Paulo, no máximo 2 por lote), sobretudo em
  administrativo, constitucional, previdenciário, consumidor e temas
  com marco temporal ou regra que muda. Sempre TalkingHead 3D, nunca
  whiteboard — a persona força a tecnologia no cliente.
- **Produção**: manifesto com `"apresentador": "paulo"` (o
  render_cortes emite a persona exata "Paulo, o apresentador do
  escritório do feed (personagem fictício) · voz masculina jovem
  própria · escritório" + envelopeAudio); publicação pela
  attachPovVideo como os demais apresentadores (a action recusa Paulo
  com voz feminina). Roteiro 55–140 palavras, beats com `ate` preciso,
  números como se fala.
- **Estreia**: ARE 1.487.739 ED-segundos/PE, Tema 1.308 RG
  (Informativo STF 1236/2026, piso do magistério para temporário só a
  partir de 2027, sem retroativo) — "Professor temporário tem direito
  ao piso nacional. Mas desde quando? Aí está o detalhe." — 36s,
  migração 0016, manifesto e narração em
  `cortes/2026-12-30-paulo-estreia/`.

## Julia — oitavo perfil + luz de todos + cabelo Paulo/Marina + corte de busto (30/12/2026)

Pedido do Phelipe, com o arquivo do modelo (`model_1_9rek.glb`):
"Crie também a personagem Julia. Ja com a iluminação, posição da
camera e posição dos olhos corrigida." Depois, na mesma rodada:
"Todos os personagem estão no escuro"; textura do cabelo do Paulo e
da Marina mais realista sem pesar; e otimização de busto (só aparece
o busto, parte de baixo não carregar ou com qualidade reduzida).

- **Avatar**: modelo AvatarSDK enviado por ele (cabelo escuro em
  cartões com alfa, brinco, colar, morphs ARKit — sem visemas;
  VISEME_EXTRAS sintetiza na carga), aliviado de 14,1 MB para 6,2 MB
  na passada AvatarSDK (deltas <0,5 mm esparsificados, pesos uint8
  somando 255 conferidos em todas as meshes, normais int8, UV uint16,
  cor 1024px JPEG, dados menores, alfa do cabelo em PNG RGBA lossless
  otimizado com 256 níveis, RGBA idêntico ao original; nenhum morph
  podado). Arquivo: `client/src/assets/avatar-julia-3d.glb`. Nasce com
  câmera padrão AvatarSDK centralizada, olhar corrigido (ossos dos
  olhos girados 0,28 rad como a Malu + contato visual 1/1, headMove
  0/0, pose frontal, íris recentralizada), cílios desativados e hair
  cards tratados.
- **Cenário**: escritório jurídico claro contemporâneo gerado uma vez
  (`cenario-escritorio-julia.webp`, banco `escritorio-0cd4c13c`):
  paredes marfim, terracota e verde-sálvia, estantes de carvalho claro,
  janela com cortina translúcida, plantas, luminária de latão e
  mesa/cadeira só nos cantos inferiores. Selo "Julia explica ·
  Escritório claro", monograma "J" terracota/sálvia.
- **Persona e voz**: acolhedora, clara e prática (traduz juridiquês
  para a vida real, consequência prática, pegadinha de prova), foco
  civil/família/previdenciário/consumidor. Voz feminina própria
  acolhedora (`avocado_v2:MAI_01_pt_br_4245240a`, velocidade 100).
  Persona exata: "Julia, a apresentadora acolhedora do feed
  (personagem fictício) · voz feminina própria · escritório claro".
  Manifesto com `"apresentador": "julia"`.
- **Cota**: 1–2 dos 3–5 de apresentador (Malu+Julia no máximo 2).
  Sempre TalkingHead 3D, nunca whiteboard.
- **Estreia**: REsp 1.676.801-MG (Informativo STJ 910/2026, VGBL fora
  do inventário) — "O VGBL entra no inventário? O Superior Tribunal
  de Justiça disse que não." — 39,2s, migração 0018, forced alignment
  387 fonemas (pausas −35,2 dB rel.), manifesto e narração em
  `cortes/2026-12-30-julia-estreia/`.
- **Iluminação de todos os 3D** (relato: todos no escuro): ambiente
  quente 0,95→1,55, chave mais frontal e branca (theta 0,62→0,45,
  10,5→15), rim azul-pálido 44→52, exposição 1,38→1,28 para não
  estourar. Mesmas três luzes explícitas, sem sombras/ambiente —
  custo igual. Confirmação final no aparelho do Phelipe.
- **Cabelo Paulo/Marina**: mapas de cor 1024px realçados no lugar
  (detalhe local de fio, lift quente do preto esmagado, RGB em passos
  de 2 para segurar o PNG — Paulo 998→981 KB com alfa de 256 níveis;
  Marina alfa desposterizado 56→219 níveis com cobertura preservada,
  304→865 KB) e mapas normais de cabelo em 1024px (Paulo restaurado
  do arquivo enviado; Marina ampliado+sharpen+renormalizado).
  Material: alphaTest 0,35→0,28, roughness máx. 0,55→0,45,
  anisotropia até 16 nos mapas de cabelo.
- **Corte de busto** (todos os GLBs do elenco): câmera "upper" nunca
  mostra abaixo de ~1,25 m; triângulos de corpo/roupa/look/sapatos/
  bottom inteiramente abaixo de 1,02 m removidos (vértices remapeados,
  skinning do busto intacto, esqueleto e morphs preservados —
  conferido contra os arquivos pré-corte), texturas exclusivas de
  sapato/bottom em 128px, mesh oculta de cílios AvatarSDK (6.300
  vértices) reduzida a token de 3 vértices com os 29 morphs. Cabeça,
  cabelo, dentes, olhos, acessórios e roupa visível em qualidade
  cheia. Mantido só onde o probe confirmou avatar centrado e
  iluminado (Marina 3,7→3,2; Thiago 4,7→4,0; João 2,8→2,2 MB;
  elenco 28,9→28,0 MB): o mesmo corte nos AvatarSDK só-ARKit
  (Malu/Paulo/Julia) deixou os três afundados abaixo do palco no
  probe, apesar de GLBs estruturalmente válidos, então eles vão
  sem corte (5,8/6,5/6,2 MB) até achar a causa. Troca futura de
  modelo reaplica o corte e confirma o enquadramento visualmente
  antes de publicar.
