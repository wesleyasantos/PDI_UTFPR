# Script que converte as fotos HEIC do celular para PNG, todas com o mesmo tamanho (512x512),
# e já separa as imagens em uma pasta para cada classe.
# Os HEIC originais não são mexidos, o resultado vai para outra pasta.

import argparse                                   # para ler as opções que eu passo no terminal
import csv                                        # para ler o class_codes.csv
import io                                         # para tratar o perfil de cor (bytes) como se fosse um arquivo
import os                                         # para saber quantos núcleos o computador tem
import re                                         # para conferir se o nome do arquivo está no padrão
import sys                                        # para encerrar o script quando der problema
from concurrent.futures import ProcessPoolExecutor  # para converter várias fotos ao mesmo tempo
from pathlib import Path                          # para trabalhar com caminhos de pasta e arquivo

from PIL import Image, ImageCms, ImageOps         # Pillow: abrir a imagem, mexer na cor e na rotação
import pillow_heif                                # faz o Pillow conseguir abrir arquivos HEIC

# sem essa linha o Image.open() não abre .heic
pillow_heif.register_heif_opener()

# pastas e arquivo que o script usa (dá para trocar --src e --dst no terminal)
SRC_DEFAULT = Path("data/dataset/ft-DB")          # onde estão os HEIC já renomeados
DST_DEFAULT = Path("data/dataset/ft-DB-png")      # onde vão ficar os PNG
CODES_CSV = Path("data/class_codes.csv")          # tabela com o número e o nome de cada classe

# formato do nome das fotos: <CLASSID>-<SEQ>-V1|V2-B|W.heic, por exemplo 0-01-V1-W.heic
# grupo 1 = número da classe, 2 = número da instância, 3 = vista (V1/V2), 4 = fundo (B/W)
NAME_RE = re.compile(r"^(\d+)-(\d{2,})-(V[12])-([BW])\.heic$", re.IGNORECASE)


def load_classes(path: Path) -> dict:
    # lê o class_codes.csv e devolve um dicionário {número: nome}, tipo {0: 'apple', 1: 'banana'}
    with open(path, encoding="utf-8") as f:
        return {int(r["class_id"]): r["class_name"] for r in csv.DictReader(f)}


def convert_one(args):
    # converte uma foto só (cada processo chama essa função para uma foto)
    # devolve o nome da foto, o tamanho original e uma mensagem:
    # None se deu certo, "aviso..." se só a cor deu problema, "ERRO..." se não converteu
    # tem try/except para uma foto com problema não parar o resto
    src, dst, size = args
    try:
        im = Image.open(src)

        # guardo o perfil de cor antes de mexer na imagem, senão posso perder ele
        icc = im.info.get("icc_profile")

        # arruma a rotação (foto tirada em pé ou deitada) e deixa a imagem em RGB
        im = ImageOps.exif_transpose(im).convert("RGB")

        # calcula o corte quadrado no centro da foto
        # o lado do quadrado é a menor dimensão (largura ou altura)
        w, h = im.size
        side = min(w, h)
        left, top = (w - side) // 2, (h - side) // 2

        # corto o quadrado e já diminuo para size x size no mesmo passo
        # fazendo junto não precisa redimensionar duas vezes e a imagem fica melhor
        im = im.resize((size, size), Image.LANCZOS, box=(left, top, left + side, top + side))

        # o iPhone grava a cor em Display P3, aqui converto para sRGB
        # se não converter, as cores podem aparecer meio apagadas em alguns programas
        # faço depois de diminuir porque com a imagem menor é mais rápido
        if icc:
            try:
                profile = ImageCms.ImageCmsProfile(io.BytesIO(icc))  # perfil de cor da foto
                im = ImageCms.profileToProfile(im, profile, ImageCms.createProfile("sRGB"),
                                               renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
                                               outputMode="RGB")
            except Exception as e:  # se o perfil estiver com problema, segue com as cores que estão
                return src.name, (w, h), f"aviso: conversão de cor ignorada ({e})"

        # cria a pasta da classe se ainda não existir e salva o PNG
        dst.parent.mkdir(parents=True, exist_ok=True)
        im.save(dst, format="PNG", compress_level=6)  # PNG RGB de 8 bits
        return src.name, (w, h), None
    except Exception as e:
        # qualquer outro problema (arquivo corrompido, disco cheio...) vira uma mensagem de erro
        return src.name, None, f"ERRO: {e}"


def main() -> int:
    # --- opções que dá para passar no terminal ---
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", type=Path, default=SRC_DEFAULT, help="pasta com os HEIC renomeados")
    ap.add_argument("--dst", type=Path, default=DST_DEFAULT, help="pasta de saída (uma subpasta por classe)")
    ap.add_argument("--size", type=int, default=512, help="lado do quadrado final em pixels (padrão 512)")
    ap.add_argument("--workers", type=int, default=min(4, os.cpu_count() or 1), help="processos em paralelo")
    ap.add_argument("--overwrite", action="store_true", help="refaz PNGs que já existem")
    ap.add_argument("--dry-run", action="store_true", help="não grava nada; só lista o plano")
    a = ap.parse_args()

    # se origem e destino forem a mesma pasta os PNG iam ficar misturados com os HEIC
    if a.src.resolve() == a.dst.resolve():
        sys.exit("a pasta de saída não pode ser a mesma da origem")
    classes = load_classes(CODES_CSV)

    # --- monto a lista das fotos que precisam ser convertidas ---
    jobs, bad = [], []
    for p in sorted(a.src.glob("*.heic")):
        m = NAME_RE.match(p.name)
        # nome fora do padrão ou classe que não existe no class_codes.csv
        if not m or int(m.group(1)) not in classes:
            bad.append(p.name)
            continue
        # o PNG vai para <destino>/<nome da classe>/<mesmo nome da foto>.png
        out = a.dst / classes[int(m.group(1))] / (p.stem + ".png")
        # se o PNG já existe eu pulo, só refaz com --overwrite
        if out.exists() and not a.overwrite:
            continue
        jobs.append((p, out, a.size))
    # se achou algum nome errado eu paro antes de converter qualquer coisa
    if bad:
        sys.exit(f"{len(bad)} arquivo(s) fora do padrão <CLASSID>-<SEQ>-V#-B|W.heic, ex.: {bad[:3]}")

    print(f"{len(jobs)} foto(s) a converter -> {a.dst} ({a.size}x{a.size}, PNG 8 bits, sRGB)")

    # --- com --dry-run (ou se não tem nada para fazer) só mostro 5 exemplos e termino ---
    if a.dry_run or not jobs:
        for src, out, _ in jobs[:5]:
            print(f"  {src.name} -> {out.relative_to(a.dst)}")
        print("dry-run: nada foi gravado" if a.dry_run else "nada a fazer")
        return 0

    # --- converte as fotos, várias ao mesmo tempo ---
    errors, warnings = [], []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        # o map devolve os resultados na mesma ordem da lista, i é quantas já terminaram
        for i, (name, _orig, msg) in enumerate(ex.map(convert_one, jobs), 1):
            if msg:  # separo o que é erro do que é só aviso
                (errors if msg.startswith("ERRO") else warnings).append(f"{name}: {msg}")
            # mostra o andamento a cada 50 fotos e na última
            if i % 50 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)}")
    for w in warnings:
        print(w)
    for e in errors:
        print(e)

    # conferência final: todos os PNG têm que ter exatamente o tamanho pedido
    dims = {Image.open(p).size for p in a.dst.rglob("*.png")}
    total = sum(1 for _ in a.dst.rglob("*.png"))
    print(f"{total} PNG em {a.dst} | dimensões distintas: {sorted(dims)} | erros: {len(errors)}")
    # devolve 1 (deu problema) se teve erro ou se algum PNG ficou com tamanho diferente
    return 1 if errors or dims != {(a.size, a.size)} else 0


# só roda o main quando eu executo o arquivo direto
# no Windows isso também é preciso para a conversão em paralelo funcionar
if __name__ == "__main__":
    sys.exit(main())
