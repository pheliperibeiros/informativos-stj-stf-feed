#!/usr/bin/env python3
"""Produção barata de vídeos do feed — faceless e "Marina/Rafael explica".

Dois tipos de corte barato no mesmo manifesto (campo "tipo" por corte):
- "faceless" (padrão): motion graphics sem rosto, ilustrações do banco
  mudando a cada cena sobre a narração de quarta.
- "apresenta" ("Marina/Rafael explica"): os DOIS apresentadores
  vetoriais do feed — Marina para a voz feminina de quarta, Rafael
  para a voz masculina (campo "apresentador": "marina"|"rafael" no
  corte, combinando com a voz que narra; o personagem exibido no app
  é escolhido pela persona publicada, então voz e personagem TÊM que
  combinar — a primeira leva saiu com voz masculina sob a Marina e o
  Phelipe corrigiu em 29/12/2026). O arquivo é a placa da cena:
  imagem relacionada ao tema em TELA CHEIA mudando a cada beat pelo
  conceito, chão da cena embaixo e legenda em painel de fala à
  esquerda; o apresentador vetorial entra no cliente ancorado no
  chão da cena (nunca solto no meio do vídeo, nunca fundo em formato
  de slide/painel de texto — regra do Phelipe, 29/12/2026).
  NÃO é POV e NÃO anima a boca de foto: a
  versão boneco foi rejeitada pelo Phelipe em 29/12/2026 ("ficou
  horrível") — rosto falando de verdade só em vídeo gerado. Zero
  geração nova por vídeo: é assim que cabem 3–5 por semana sem
  comprometer os tokens. O POV realista gerado (caro, 8–12s, parte
  fictícia) vira peça excepcional, no máximo 1 por mês.
  ("pov" no manifesto é aceito como alias antigo de "apresenta".)

O agente de quarta NÃO gera vídeo, imagem nem narração novos e NÃO escreve
comandos ffmpeg: ele só escreve um manifesto JSON pequeno e chama este
script uma vez para o lote inteiro. Tudo o resto é reaproveitamento:

- narração: corte do áudio do episódio de quarta (vozes feminina/Marina e masculina/Rafael);
- ilustração: banco de matérias-primas (~/workspace/informativos-stj-stf/
  banco-imagens, ver banco.py) — cada cena pesca uma imagem limpa
  etiquetada pelo conceito do beat (depois categoria, menos usadas
  primeiro) e o uso fica registrado no índice; sem banco, cai para o
  acervo por ramo do espaço. Beat longo é cortado em cenas de até ~6s
  para a imagem mudar e segurar a atenção;
- faixa de duração do vídeo barato: 20–60s (o caro, POV realista
  gerado, é curto: 8–12s, no máximo 1 por semana). O QA reprova corte
  fora da faixa;
- estilo: gira sozinho (neon/editorial/pop/noir/blueprint/warm) pela
  semana ISO + posição do corte no lote;
- montagem: cartão por beat (PIL) + zoom lento + fade, legendas do beat,
  encode leve p/ iPhone (360x640, H.264 Main, ~320k, AAC mono, faststart);
- QA: ffprobe confere resolução/duração/áudio/tamanho e imprime um JSON
  de uma linha por corte (sem gastar tokens ouvindo/vendo o vídeo);
- lipsync: corte "apresenta" emite `envelopeAudio` no JSON de resultado
  (envelope RMS de 40ms da narração final, ~400 bytes) — passar verbatim
  p/ attachPovVideo; é ele que faz a boca do apresentador fechar nas
  pausas reais e abrir nas vogais fortes, sem custo de geração.

Uso:
  python3 render_cortes.py manifesto.json [--saida DIR]

Manifesto:
{
  "data": "2027-01-06",
  "cortes": [{
    "slug": "iss-tema-118",
    "categoria": "tributario",
    "gancho": "O ISS não entra na base do PIS e da Cofins.",
    "palavra_chave": "ISS fora",
    "audio": "corte-iss.mp3",            // OU episodio+inicio+fim (segundos)
    "episodio": "../episodio.mp3", "inicio": 123.4, "fim": 148.9,
    "beats": [{"ate": 5.0, "rotulo": "O gancho", "texto": "...",
               "conceito": "tributo"}, ...],  // conceito = etiqueta do banco
    "estilo": "neon"                      // opcional; padrão = rotação
  }]
}
Caminhos relativos são resolvidos a partir da pasta do manifesto.
Saída padrão: ~/workspace/informativos-stj-stf/cortes/<data>/
"""
import argparse
import array
import base64
import json
import math
import os
import subprocess
import sys
import textwrap
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ASSETS = Path.home() / "workspace/ts-spaces/informativos-stj-e-stf/client/src/assets"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 720, 1280  # cartão 2x; encode final 360x640

ESTILOS = ["neon", "editorial", "pop", "noir", "blueprint", "warm"]
PALETAS = {
    # fundo, painel, texto, destaque, tinta do chip
    "neon":      ((11, 6, 32),   (18, 10, 48),  (245, 245, 255), (34, 255, 204), (255, 46, 166)),
    "editorial": ((244, 234, 213), (255, 251, 240), (20, 38, 74), (193, 154, 61), (20, 38, 74)),
    "pop":       ((255, 210, 31), (255, 246, 214), (24, 24, 24), (230, 40, 60), (30, 90, 220)),
    "noir":      ((14, 14, 16),  (26, 26, 30),  (240, 238, 232), (220, 40, 50), (240, 238, 232)),
    "blueprint": ((10, 42, 94),  (13, 54, 120), (235, 244, 255), (90, 200, 255), (255, 210, 90)),
    "warm":      ((43, 22, 8),   (62, 34, 14),  (255, 240, 222), (255, 150, 60), (255, 205, 120)),
}
# Conceito -> categoria do acervo (só quando o manifesto não traz categoria).
CONCEITOS = {
    "prisao": "penal", "crime": "penal", "investigacao": "processual-penal",
    "prova": "processual-penal", "tributo": "tributario", "imposto": "tributario",
    "fazenda": "tributario", "heranca": "civil", "familia": "civil",
    "contrato": "civil", "consumidor": "consumidor", "trabalho": "trabalhista",
    "servidor": "administrativo", "previdencia": "previdenciario",
    "aposentadoria": "previdenciario", "constituicao": "constitucional",
    "processo": "processual-civil", "prazo": "processual-civil",
}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} falhou: {r.stderr[-800:]}")
    return r.stdout


def duracao(path: Path) -> float:
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
               "-of", "csv=p=0", str(path)])
    return float(out.strip())


def envelope_audio(path: Path) -> str:
    """Envelope de volume da narração p/ o lipsync do apresentador vetorial.

    RMS a cada 40ms do áudio FINAL (já com loudnorm), dB -55..-8
    mapeado p/ 0..15, empacotado 2 amostras por byte, base64
    (~400 bytes num corte de 25s). O cliente usa isso p/ fechar a
    boca dele/dela nas pausas reais da voz, abrir mais nas vogais fortes
    e alinhar o roteiro aos trechos falados — sincronia com a voz de
    verdade, sem gerar nada e sem rotear o áudio no navegador (o que
    poderia silenciar o vídeo no webview do iPhone). Quem publica o
    corte passa este valor verbatim como `envelopeAudio` na action
    attachPovVideo."""
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1",
         "-ar", "8000", "-f", "s16le", "-"], capture_output=True)
    amostras = array.array("h")
    amostras.frombytes(r.stdout[: len(r.stdout) // 2 * 2])
    janela = 320  # 40ms a 8kHz
    valores = []
    for i in range(0, len(amostras) - janela + 1, janela):
        trecho = amostras[i:i + janela]
        rms = math.sqrt(sum(x * x for x in trecho) / janela) / 32768
        db = 20 * math.log10(rms + 1e-7)
        valores.append(max(0, min(15, round((db + 55) / 47 * 15))))
    empacotado = bytes(
        (valores[i] << 4) | (valores[i + 1] if i + 1 < len(valores) else 0)
        for i in range(0, len(valores), 2))
    return base64.b64encode(empacotado).decode()


def ilustracao(categoria: str) -> Path:
    nome = f"ramo-{categoria}.webp"
    p = ASSETS / nome
    return p if p.exists() else ASSETS / "ramo-constitucional.webp"


class Banco:
    """Banco de imagens: pesca limpa por conceito/categoria, menos
    usadas primeiro, sem repetir a cena anterior; registra os usos."""

    def __init__(self):
        raiz = Path(os.environ.get(
            "BANCO_IMAGENS_DIR",
            Path.home() / "workspace/informativos-stj-stf/banco-imagens"))
        self.indice_path = raiz / "index.json"
        self.raiz = raiz
        self.registros = []
        if self.indice_path.exists():
            self.registros = json.loads(
                self.indice_path.read_text()).get("imagens", [])

    def escolher(self, conceito, categoria, evitar_id):
        candidatas = [r for r in self.registros
                      if not r.get("tem_rosto") and not r.get("tem_texto")
                      and (self.raiz / r["arquivo"]).exists()]
        if not candidatas:
            return None, None

        def pontos(r):
            return (2 if conceito and r["conceito"] == conceito else 0) + \
                   (1 if categoria and r["categoria"] == categoria else 0)

        candidatas.sort(key=lambda r: (-pontos(r), r["usos"], r["id"]))
        escolhida = next((r for r in candidatas if r["id"] != evitar_id),
                         candidatas[0])
        escolhida["usos"] += 1
        return self.raiz / escolhida["arquivo"], escolhida["id"]

    def salvar(self):
        if self.registros:
            self.indice_path.write_text(json.dumps(
                {"imagens": self.registros}, ensure_ascii=False, indent=2))


def fonte(tamanho, bold=True):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, tamanho)


def texto_quebrado(draw, texto, fnt, largura):
    linhas = []
    for paragrafo in texto.split("\n"):
        atual = ""
        for palavra in paragrafo.split():
            teste = f"{atual} {palavra}".strip()
            if draw.textlength(teste, font=fnt) <= largura:
                atual = teste
            else:
                if atual:
                    linhas.append(atual)
                atual = palavra
        if atual:
            linhas.append(atual)
    return linhas


def cartao(corte, beat, idx, total, estilo, destino: Path, imagem=None, cena=0):
    fundo, painel, texto_cor, destaque, chip = PALETAS[estilo]
    img = Image.new("RGB", (W, H), fundo)
    draw = ImageDraw.Draw(img, "RGBA")

    # Ilustração do banco (ou do acervo por ramo), reenquadrada a cada
    # cena (zoom/offset giram pelo índice da cena, não só do beat).
    fonte_arte = imagem or ilustracao(corte.get("categoria", "outros"))
    arte = Image.open(fonte_arte).convert("RGB")
    altura_arte = int(H * 0.56)
    zoom = 1.0 + 0.16 * (cena % 4)
    escala = max(W / arte.width, altura_arte / arte.height) * zoom
    arte = arte.resize((int(arte.width * escala), int(arte.height * escala)))
    ox = int((arte.width - W) * ((cena * 37) % 100) / 100)
    oy = int((arte.height - altura_arte) * ((cena * 53) % 100) / 100)
    img.paste(arte.crop((ox, oy, ox + W, oy + altura_arte)), (0, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    # Véu da cor do estilo sobre a arte (identidade sem gerar imagem nova).
    draw.rectangle([0, 0, W, altura_arte], fill=fundo + (70,))
    draw.rectangle([0, altura_arte, W, H], fill=painel)
    draw.rectangle([0, altura_arte, W, altura_arte + 8], fill=destaque)

    # Segmentos de progresso (um por beat).
    margem, gap = 36, 10
    seg = (W - 2 * margem - gap * (total - 1)) / total
    for i in range(total):
        x = margem + i * (seg + gap)
        cor = destaque if i <= idx else texto_cor
        alfa = 255 if i <= idx else 70
        draw.rounded_rectangle([x, 30, x + seg, 38], 4, fill=cor + (alfa,))

    # Chip do beat.
    rotulo = (beat.get("rotulo") or "").upper()
    f_chip = fonte(30)
    largura_chip = draw.textlength(rotulo, font=f_chip) + 44
    draw.rounded_rectangle([margem, altura_arte + 36, margem + largura_chip,
                            altura_arte + 92], 28, fill=chip)
    cor_chip = fundo if estilo in ("neon", "blueprint", "warm", "noir") else (255, 255, 255)
    if estilo == "pop":
        cor_chip = (255, 255, 255)
    draw.text((margem + 22, altura_arte + 48), rotulo, font=f_chip, fill=cor_chip)

    y = altura_arte + 128
    if idx == 0 and corte.get("palavra_chave"):
        f_chave = fonte(84)
        for linha in texto_quebrado(draw, corte["palavra_chave"], f_chave, W - 2 * margem)[:2]:
            draw.text((margem, y), linha, font=f_chave, fill=destaque)
            y += 96
        y += 10
    # Legenda = texto exato do beat (o que a voz está dizendo).
    f_legenda = fonte(44, bold=False)
    for linha in texto_quebrado(draw, beat["texto"], f_legenda, W - 2 * margem)[:6]:
        draw.text((margem, y), linha, font=f_legenda, fill=texto_cor)
        y += 58
    draw.rectangle([margem, y + 14, margem + 120, y + 22], fill=destaque)
    draw.text((margem, H - 64), "Informativos STJ e STF · corte de quarta",
              font=fonte(26, bold=False), fill=texto_cor + (160,))
    img.save(destino)


def cortar_audio(corte, base: Path, destino: Path) -> Path:
    if corte.get("audio"):
        return (base / corte["audio"]).resolve()
    episodio = (base / corte["episodio"]).resolve()
    inicio, fim = float(corte["inicio"]), float(corte["fim"])
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(inicio), "-to", str(fim),
         "-i", str(episodio),
         "-af", "afade=t=in:d=0.08,afade=t=out:st=%.2f:d=0.12" % (fim - inicio - 0.12),
         str(destino)])
    return destino


def montar(corte, base: Path, saida: Path, estilo: str, banco: Banco,
           cartao_fn=None, tipo="faceless") -> dict:
    slug = corte["slug"]
    trabalho = saida / f".{slug}"
    trabalho.mkdir(parents=True, exist_ok=True)
    audio = cortar_audio(corte, base, trabalho / "audio.wav")
    total_audio = duracao(audio)
    beats = corte["beats"]
    if not corte.get("categoria") and corte.get("conceito"):
        corte["categoria"] = CONCEITOS.get(corte["conceito"], "outros")

    # Cenas: beat longo (vídeo barato pode ter 20–60s) é cortado em
    # cenas de até ~6s, cada uma com uma imagem nova do banco pescada
    # pelo conceito do beat — a imagem muda, a legenda acompanha a voz.
    segmentos = []
    imagens_usadas = []
    ultima_imagem = None
    cena_global = 0
    anterior = 0.0
    for i, beat in enumerate(beats):
        fim = total_audio if i == len(beats) - 1 else min(float(beat["ate"]), total_audio)
        dur_beat = max(fim - anterior, 0.8)
        anterior = fim
        n_cenas = max(1, math.ceil(dur_beat / 6.0))
        dur_cena = dur_beat / n_cenas
        conceito = beat.get("conceito") or beat.get("cena") or corte.get("conceito")
        for s in range(n_cenas):
            imagem, imagem_id = banco.escolher(
                conceito, corte.get("categoria"), ultima_imagem)
            if imagem_id:
                imagens_usadas.append(imagem_id)
                ultima_imagem = imagem_id
            png = trabalho / f"beat{i}cena{s}.png"
            (cartao_fn or cartao)(corte, beat, i, len(beats), estilo, png,
                                  imagem=imagem, cena=cena_global)
            seg_mp4 = trabalho / f"seg{cena_global}.mp4"
            direcao = ("min(zoom+0.0011,1.13)" if cena_global % 2 == 0
                       else "max(1.13-0.0011*on,1.0)")
            run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", str(png),
                 "-vf", (f"scale=1440:2560,zoompan=z='{direcao}':d={int(dur_cena * 24)}"
                         f":s=720x1280:fps=24,fade=t=in:d=0.18,fade=t=out:st={dur_cena - 0.18:.2f}:d=0.18"),
                 "-t", f"{dur_cena:.2f}", "-c:v", "libx264", "-preset", "veryfast",
                 "-crf", "20", "-pix_fmt", "yuv420p", str(seg_mp4)])
            segmentos.append(seg_mp4)
            cena_global += 1

    lista = trabalho / "lista.txt"
    lista.write_text("".join(f"file '{s.name}'\n" for s in segmentos))
    destino = saida / f"{slug}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
         "-i", str(audio),
         "-vf", "scale=360:640", "-r", "24",
         "-c:v", "libx264", "-profile:v", "main", "-level", "3.0",
         "-preset", "medium", "-crf", "29", "-maxrate", "320k", "-bufsize", "640k",
         "-g", "24", "-pix_fmt", "yuv420p",
         "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
         "-c:a", "aac", "-ac", "1", "-b:a", "48k", "-ar", "44100",
         "-shortest", "-movflags", "+faststart", str(destino)])

    # QA determinístico (sem ouvir/ver: só ffprobe).
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_streams",
                            "-show_format", "-of", "json", str(destino)]))
    video = next(s for s in probe["streams"] if s["codec_type"] == "video")
    tem_audio = any(s["codec_type"] == "audio" for s in probe["streams"])
    dur_final = float(probe["format"]["duration"])
    tamanho = int(probe["format"]["size"])
    # Faixa do vídeo barato: 20–60s (tolerância de meio segundo nas
    # bordas). Fora disso, REVISAR: encurtar/esticar o bloco de corte,
    # nunca publicar fora da faixa combinada.
    na_faixa = 19.5 <= dur_final <= 60.5
    ok = (video["width"] == 360 and video["height"] == 640 and tem_audio
          and abs(dur_final - total_audio) < 0.8 and tamanho < 3_500_000
          and na_faixa)
    apresentador = (corte.get("apresentador") or "").lower()
    persona = {
        # Elenco (29/12/2026): whiteboard vetorial Lívia (voz feminina)
        # e Caio (voz masculina); talking heads 3D Marina (Avaturn,
        # voz feminina), Thiago (AvatarSDK, voz masculina) e Malu
        # (MPFB, voz própria). "rafael" é o nome antigo do Caio.
        "livia": "Lívia, a apresentadora whiteboard do feed (personagem fictício) · voz feminina",
        "caio": "Caio, o apresentador whiteboard do feed (personagem fictício) · voz masculina",
        "marina": "Marina, a apresentadora do feed (personagem fictício) · voz feminina de quarta",
        "thiago": "Thiago, o apresentador do feed (personagem fictício) · voz masculina",
        "rafael": "Rafael, o apresentador do feed (personagem fictício) · voz masculina de quarta",
        # Malu (29/12/2026): avatar MPFB 3D, persona irreverente,
        # estúdio de podcast, voz feminina própria (não a de quarta).
        "malu": "Malu, a apresentadora irreverente do feed (personagem fictício) · voz feminina própria · estúdio de podcast",
        # João (30/12/2026): modelo Avaturn enviado pelo Phelipe,
        # avatar 3D de terno azul-marinho no escritório realista,
        # voz masculina própria calma e profissional (não a de
        # quarta do Thiago/Caio), persona direta e analítica.
        "joao": "João, o apresentador do escritório do feed (personagem fictício) · voz masculina própria · escritório",
        # Paulo (30/12/2026): modelo AvatarSDK enviado pelo
        # Phelipe, avatar 3D no escritório realista claro, voz
        # masculina jovem própria (não a de quarta do Thiago/Caio
        # nem a calma do João), fala direta e didática.
        "paulo": "Paulo, o apresentador do escritório do feed (personagem fictício) · voz masculina jovem própria · escritório",
        # Julia (30/12/2026): modelo AvatarSDK enviado pelo
        # Phelipe, avatar 3D no escritório claro contemporâneo,
        # voz feminina própria acolhedora (não a de quarta da
        # Marina/Lívia nem a animada da Malu), persona acolhedora,
        # clara e prática.
        "julia": "Julia, a apresentadora acolhedora do feed (personagem fictício) · voz feminina própria · escritório claro",
    }.get(apresentador)
    return {"slug": slug, "tipo": tipo, "arquivo": str(destino), "estilo": estilo,
            **({"apresentador": apresentador, "persona": persona}
               if tipo == "apresenta" and persona else {}),
            **({"envelopeAudio": envelope_audio(destino)}
               if tipo == "apresenta" else {}),
            "duracao_s": round(dur_final, 1), "kb": tamanho // 1024,
            "cenas": cena_global, "imagens_banco": imagens_usadas,
            "qa": "ok" if ok else "REVISAR",
            **({} if na_faixa else
               {"motivo": "fora da faixa do barato (20-60s)"})}


# ---------------------------------------------------------------------------
# "Marina/Rafael explica" — apresentadores VETORIAIS do feed (HTML/CSS/JS).
#
# A primeira versão animava a boca do retrato parado sobre a narração
# (patch esticado + elipse escura, 12 fps): ficou horrível e o Phelipe
# rejeitou em 29/12/2026. A segunda era só um selo estático do retrato.
# A terceira (proposta do Phelipe) é personagem ilustrada em camadas
# SVG animada pelo motor do navegador no cliente
# (client/src/MarinaPresenter.tsx) — e são DOIS: Marina (voz feminina)
# e Rafael (voz masculina), o sistema exibe o que combina com a voz.
# Este script monta a placa da CENA: imagem relacionada ao tema em
# tela cheia mudando a cada beat pelo conceito do banco, chão da cena
# embaixo, legenda em painel de fala à esquerda; o apresentador entra
# por cima no app ancorado no chão da cena, sincronizado com o relógio
# do vídeo e os beats do roteiro. Nada de slide (ilustração em cima +
# painel de texto embaixo) nem personagem solto no meio do vídeo —
# correção do Phelipe em 29/12/2026. Zero geração nova: 3-5/semana.
# ---------------------------------------------------------------------------
def cartao_apresenta(corte, beat, idx, total, estilo, destino: Path,
                     imagem=None, cena=0):
    """Placa da cena 'Marina/Rafael explica': ilustração relacionada
    ao tema em tela cheia (muda a cada cena pelo conceito do beat),
    véu inferior, chão da cena e legenda em painel de fala à
    esquerda — o apresentador vetorial é desenhado pelo cliente
    ancorado no chão, embaixo à direita. Identidade fixa
    (azul-marinho + dourado); o estilo giratório só muda o destaque."""
    _, _, _, destaque, _ = PALETAS[estilo]
    fundo = (10, 18, 40)
    dourado = (242, 201, 76)
    img = Image.new("RGB", (W, H), fundo)

    # Ilustração relacionada em tela cheia, reenquadrada a cada corte.
    fonte_arte = imagem or ilustracao(corte.get("categoria", "outros"))
    arte = Image.open(fonte_arte).convert("RGB")
    zoom = 1.0 + 0.14 * (cena % 4)
    escala = max(W / arte.width, H / arte.height) * zoom
    arte = arte.resize((int(arte.width * escala), int(arte.height * escala)))
    ox = int((arte.width - W) * ((cena * 37) % 100) / 100)
    oy = int((arte.height - H) * ((cena * 53) % 100) / 100)
    img.paste(arte.crop((ox, oy, ox + W, oy + H)), (0, 0))

    # Véu inferior p/ a legenda respirar sobre a imagem.
    veu = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dv = ImageDraw.Draw(veu)
    for y in range(H):
        alfa = int(190 * max(0.0, (y - H * 0.52) / (H * 0.48)) ** 1.5)
        if alfa:
            dv.line([(0, y), (W, y)], fill=fundo + (alfa,))
    img = Image.alpha_composite(img.convert("RGBA"), veu).convert("RGB")
    draw = ImageDraw.Draw(img, "RGBA")

    # Chão da cena: faixa inferior onde o apresentador fica ancorado.
    chao_y = int(H * 0.88)
    draw.rectangle([0, chao_y, W, H], fill=(10, 16, 32, 235))
    draw.rectangle([0, chao_y, W, chao_y + 4], fill=dourado + (200,))

    margem, gap = 72, 10
    seg = (W - 2 * margem - gap * (total - 1)) / total
    for i in range(total):
        x = margem + i * (seg + gap)
        draw.rounded_rectangle(
            [x, 52, x + seg, 60], 4,
            fill=dourado + (255,) if i <= idx else (255, 255, 255, 80))

    # Palavra-chave do gancho sobre a imagem, canto superior esquerdo.
    if idx == 0 and corte.get("palavra_chave"):
        f_chave = fonte(72)
        linhas = texto_quebrado(draw, corte["palavra_chave"], f_chave,
                                int(W * 0.62))[:2]
        largura = max(draw.textlength(l, font=f_chave) for l in linhas)
        y = 110
        draw.rounded_rectangle(
            [margem - 24, y - 18, margem + largura + 24,
             y + 84 * len(linhas) + 6], 24, fill=fundo + (225,))
        for linha in linhas:
            draw.text((margem, y), linha, font=f_chave, fill=dourado)
            y += 84

    # Legenda = texto exato do beat, em painel de fala à esquerda,
    # acima do chão e sem passar atrás do apresentador (direita).
    apresentador = (corte.get("apresentador") or "").lower()
    nome = {"livia": "LÍVIA", "caio": "CAIO", "marina": "MARINA",
            "thiago": "THIAGO", "rafael": "RAFAEL", "malu": "MALU",
            "joao": "JOÃO", "paulo": "PAULO", "julia": "JULIA"}.get(apresentador, "")
    rotulo = (beat.get("rotulo") or "").upper()
    f_chip = fonte(27)
    f_legenda = fonte(43, bold=False)
    linhas = texto_quebrado(draw, beat["texto"], f_legenda,
                            int(W * 0.52))[:6]
    altura_painel = 64 + 58 * len(linhas) + 28
    y_painel = chao_y - 36 - altura_painel
    draw.rounded_rectangle(
        [margem - 24, y_painel, margem + int(W * 0.52) + 24,
         y_painel + altura_painel], 28, fill=fundo + (205,))
    chip = f"{nome} · {rotulo}" if nome else rotulo
    draw.text((margem, y_painel + 20), chip, font=f_chip, fill=destaque)
    y = y_painel + 68
    for linha in linhas:
        draw.text((margem, y), linha, font=f_legenda, fill=(245, 247, 255))
        y += 58
    img.save(destino)


def montar_apresenta(corte, base: Path, saida: Path, estilo: str,
                     banco: Banco) -> dict:
    resultado = montar(corte, base, saida, estilo, banco,
                       cartao_fn=cartao_apresenta, tipo="apresenta")
    # Poster = frame de 1s da cena (o apresentador vetorial entra no cliente).
    destino = Path(resultado["arquivo"])
    poster = saida / f"{corte['slug']}-poster.jpg"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "1", "-i", str(destino),
         "-frames:v", "1", "-q:v", "4", str(poster)])
    resultado["poster"] = str(poster)
    return resultado


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifesto")
    ap.add_argument("--saida")
    args = ap.parse_args()
    manifesto_path = Path(args.manifesto).resolve()
    manifesto = json.loads(manifesto_path.read_text())
    data = manifesto.get("data") or date.today().isoformat()
    saida = Path(args.saida) if args.saida else (
        Path.home() / "workspace/informativos-stj-stf/cortes" / data)
    saida.mkdir(parents=True, exist_ok=True)
    semana = date.fromisoformat(data).isocalendar()[1]

    banco = Banco()
    resultados = []
    for i, corte in enumerate(manifesto["cortes"]):
        estilo = corte.get("estilo") or ESTILOS[(semana + i) % len(ESTILOS)]
        montar_fn = (montar_apresenta if corte.get("tipo") in ("apresenta", "pov")
                     else montar)
        resultados.append(montar_fn(corte, manifesto_path.parent, saida, estilo, banco))
    banco.salvar()  # usos registrados: a próxima pesca gira o acervo
    (saida / "manifesto.json").write_text(json.dumps(
        {"data": data, "cortes": resultados}, ensure_ascii=False, indent=2))
    for r in resultados:
        print(json.dumps(r, ensure_ascii=False))
    if any(r["qa"] != "ok" for r in resultados):
        sys.exit(1)


if __name__ == "__main__":
    main()
