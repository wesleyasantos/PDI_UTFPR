# Script que compacta a base de imagens em um tar.gz.
# Dentro do arquivo fica uma pasta ft-DB com uma subpasta para cada classe,
# mais o class_codes.csv e o equipment_metadata.json.

import sys                      # para encerrar o script quando der problema
import tarfile                  # para criar o arquivo .tar.gz
from pathlib import Path        # para trabalhar com caminhos de pasta e arquivo

# onde estão as imagens PNG (uma pasta por classe) e onde vai ficar o tar.gz
IMG_DIR = Path("data/dataset/ft-DB")
OUT_FILE = Path("release/ft-DB.tar.gz")

# arquivos extras que vão junto com as imagens
EXTRAS = [Path("data/class_codes.csv"), Path("data/equipment_metadata.json")]

# nome da pasta raiz dentro do tar.gz
ROOT = "ft-DB"

# pastas dentro de IMG_DIR que NÃO entram no tar.gz
# a "todas" tem as mesmas imagens das pastas das classes, então ia só duplicar
IGNORE = {"todas"}


def main() -> int:
    # confere se está tudo no lugar antes de começar
    if not IMG_DIR.is_dir():
        sys.exit(f"não achei a pasta de imagens: {IMG_DIR}")
    for extra in EXTRAS:
        if not extra.is_file():
            sys.exit(f"não achei o arquivo: {extra}")

    # pego só as pastas das classes (sem as da lista IGNORE)
    class_dirs = sorted(d for d in IMG_DIR.iterdir() if d.is_dir() and d.name not in IGNORE)
    if not class_dirs:
        sys.exit("nenhuma pasta de classe encontrada")

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    # cria o tar.gz
    total = 0
    with tarfile.open(OUT_FILE, "w:gz") as tar:
        # cada pasta de classe vira ft-DB/<classe>/...
        for d in class_dirs:
            for img in sorted(d.glob("*.png")):
                tar.add(img, arcname=f"{ROOT}/{d.name}/{img.name}")
                total += 1
        # os arquivos extras ficam direto na raiz ft-DB/
        for extra in EXTRAS:
            tar.add(extra, arcname=f"{ROOT}/{extra.name}")

    # --- conferência: abre o arquivo que acabei de criar e conta o que tem dentro ---
    with tarfile.open(OUT_FILE, "r:gz") as tar:
        names = tar.getnames()
    n_png = sum(1 for n in names if n.endswith(".png"))
    size_mb = OUT_FILE.stat().st_size / 1e6
    print(f"{OUT_FILE} criado: {n_png} PNG em {len(class_dirs)} classes + {len(EXTRAS)} arquivos extras, {size_mb:.1f} MB")
    return 0 if n_png == total else 1


# só roda o main quando eu executo o arquivo direto
if __name__ == "__main__":
    sys.exit(main())
