#!/usr/bin/env python3
"""Banco de matérias-primas visuais dos vídeos do feed de Informativos.

Toda imagem gerada para o feed entra aqui uma única vez, etiquetada por
conceito e categoria, para ser reaproveitada nas produções baratas
seguintes sem gerar nada de novo. O render_cortes.py escolhe as imagens
deste banco (conceito do beat > categoria > qualquer, menos usadas
primeiro) e registra cada uso no índice.

Uso:
  python3 banco.py harvest            # colhe o que já existe no espaço
  python3 banco.py add FOTO --conceito prisao --categoria penal \
      --origem gerada --descricao "cela e algemas, ilustração editorial"
  python3 banco.py list [--conceito X] [--categoria Y]
  python3 banco.py stats

Regras de etiqueta:
- tem_rosto: frame/poster de POV realista (não entra em faceless).
- tem_texto: frame com legenda/tipografia embutida (não entra como
  ilustração limpa; serve de poster/capa).
- Imagem nova gerada para um vídeo deve ser depositada LIMPA (sem
  texto) antes da montagem, com o conceito que ela ilustra.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

BANCO = Path.home() / "workspace/informativos-stj-stf/banco-imagens"
IMAGENS = BANCO / "imagens"
INDICE = BANCO / "index.json"
ASSETS = Path.home() / "workspace/ts-spaces/informativos-stj-e-stf/client/src/assets"

# Slug do vídeo existente -> (conceito, categoria) para etiquetar a colheita.
VIDEOS_CONHECIDOS = {
    "reel-herdeira": ("heranca", "civil"),
    "reel-mae-domiciliar": ("familia", "processual-penal"),
    "reel-trabalhadora": ("trabalho", "trabalhista"),
    "reel-ex-delegado": ("servidor", "administrativo"),
    "faceless-blitz": ("transito", "penal"),
    "faceless-custas": ("processo", "processual-civil"),
    "faceless-publicidade-infantil": ("consumidor", "consumidor"),
    "faceless-reconhecimento-foto": ("prova", "processual-penal"),
    "faceless-iss-tema118": ("tributo", "tributario"),
    "faceless-bem-familia": ("imovel", "civil"),
}


def carregar():
    if INDICE.exists():
        return json.loads(INDICE.read_text())
    return {"imagens": []}


def salvar(indice):
    BANCO.mkdir(parents=True, exist_ok=True)
    INDICE.write_text(json.dumps(indice, ensure_ascii=False, indent=2))


def depositar(origem_path: Path, conceito, categoria, origem, descricao,
              tem_rosto=False, tem_texto=False):
    """Copia a imagem para o banco (dedupe por sha256). Devolve o registro."""
    indice = carregar()
    dados = origem_path.read_bytes()
    sha = hashlib.sha256(dados).hexdigest()
    for reg in indice["imagens"]:
        if reg["sha256"] == sha:
            return reg, False
    IMAGENS.mkdir(parents=True, exist_ok=True)
    nome = f"{conceito}-{sha[:8]}{origem_path.suffix.lower()}"
    destino = IMAGENS / nome
    if origem_path.resolve() != destino.resolve():
        shutil.copyfile(origem_path, destino)
    try:
        from PIL import Image
        with Image.open(destino) as im:
            largura, altura = im.size
    except Exception:
        largura = altura = None
    reg = {
        "id": nome.rsplit(".", 1)[0],
        "arquivo": f"imagens/{nome}",
        "conceito": conceito,
        "categoria": categoria,
        "origem": origem,
        "descricao": descricao,
        "tem_rosto": tem_rosto,
        "tem_texto": tem_texto,
        "largura": largura,
        "altura": altura,
        "usos": 0,
        "sha256": sha,
        "depositada_em": date.today().isoformat(),
    }
    indice["imagens"].append(reg)
    salvar(indice)
    return reg, True


def duracao_video(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def harvest():
    """Colhe o acervo já pago: ilustrações por ramo (+ recortes limpos),
    posters e frames dos vídeos existentes. Idempotente (dedupe)."""
    novos = 0
    tmp = BANCO / ".harvest"
    tmp.mkdir(parents=True, exist_ok=True)
    from PIL import Image

    # 1) Ilustrações por ramo, limpas, + 3 recortes verticais de cada uma
    #    (matéria-prima derivada a custo zero: a imagem muda sem gerar).
    for arte in sorted(ASSETS.glob("ramo-*.webp")):
        categoria = arte.stem.removeprefix("ramo-")
        _, novo = depositar(arte, categoria, categoria, "ilustracao-ramo",
                            f"Ilustração editorial do ramo {categoria}")
        novos += novo
        with Image.open(arte) as im:
            im = im.convert("RGB")
            largura_alvo = int(im.height * 0.8)
            if im.width > largura_alvo:
                for i, frac in enumerate((0.0, 0.5, 1.0)):
                    x = int((im.width - largura_alvo) * frac)
                    recorte = tmp / f"{arte.stem}-recorte{i}.webp"
                    im.crop((x, 0, x + largura_alvo, im.height)).save(
                        recorte, quality=82)
                    _, novo = depositar(
                        recorte, categoria, categoria, "recorte-ramo",
                        f"Recorte {i + 1} da ilustração de {categoria}")
                    novos += novo

    # 2) Posters e frames dos vídeos já gerados (caros e baratos): o que
    #    foi pago uma vez vira matéria-prima etiquetada.
    for slug, (conceito, categoria) in VIDEOS_CONHECIDOS.items():
        faceless = slug.startswith("faceless-")
        poster = ASSETS / f"{slug}-poster.jpg"
        if poster.exists():
            _, novo = depositar(
                poster, conceito, categoria,
                "poster-faceless" if faceless else "poster-pov",
                f"Poster do vídeo {slug}",
                tem_rosto=not faceless, tem_texto=faceless)
            novos += novo
        video = ASSETS / f"{slug}.mp4"
        if video.exists():
            total = duracao_video(video)
            for i, frac in enumerate((0.2, 0.5, 0.8)):
                frame = tmp / f"{slug}-frame{i}.webp"
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-ss", f"{total * frac:.2f}",
                     "-i", str(video), "-frames:v", "1",
                     "-vf", "scale=540:-2", str(frame)], check=True)
                _, novo = depositar(
                    frame, conceito, categoria,
                    "frame-faceless" if faceless else "frame-pov",
                    f"Frame {i + 1} do vídeo {slug}",
                    tem_rosto=not faceless, tem_texto=faceless)
                novos += novo
    shutil.rmtree(tmp, ignore_errors=True)
    indice = carregar()
    print(json.dumps({"depositadas_novas": novos,
                      "total_no_banco": len(indice["imagens"])},
                     ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("harvest")
    add = sub.add_parser("add")
    add.add_argument("arquivo")
    add.add_argument("--conceito", required=True)
    add.add_argument("--categoria", required=True)
    add.add_argument("--origem", default="gerada")
    add.add_argument("--descricao", default="")
    add.add_argument("--tem-rosto", action="store_true")
    add.add_argument("--tem-texto", action="store_true")
    lst = sub.add_parser("list")
    lst.add_argument("--conceito")
    lst.add_argument("--categoria")
    sub.add_parser("stats")
    args = ap.parse_args()

    if args.cmd == "harvest":
        harvest()
    elif args.cmd == "add":
        reg, novo = depositar(Path(args.arquivo), args.conceito,
                              args.categoria, args.origem, args.descricao,
                              args.tem_rosto, args.tem_texto)
        print(json.dumps({"id": reg["id"], "nova": novo}, ensure_ascii=False))
    elif args.cmd == "list":
        for reg in carregar()["imagens"]:
            if args.conceito and reg["conceito"] != args.conceito:
                continue
            if args.categoria and reg["categoria"] != args.categoria:
                continue
            print(json.dumps({k: reg[k] for k in
                              ("id", "conceito", "categoria", "origem",
                               "tem_rosto", "tem_texto", "usos")},
                             ensure_ascii=False))
    elif args.cmd == "stats":
        imgs = carregar()["imagens"]
        limpas = [i for i in imgs if not i["tem_rosto"] and not i["tem_texto"]]
        por_conceito = {}
        for i in limpas:
            por_conceito[i["conceito"]] = por_conceito.get(i["conceito"], 0) + 1
        print(json.dumps({
            "total": len(imgs), "limpas_para_faceless": len(limpas),
            "com_rosto": sum(1 for i in imgs if i["tem_rosto"]),
            "com_texto": sum(1 for i in imgs if i["tem_texto"]),
            "usos_registrados": sum(i["usos"] for i in imgs),
            "limpas_por_conceito": dict(sorted(por_conceito.items())),
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
