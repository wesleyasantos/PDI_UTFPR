"""Renomeia as fotos ft-DB para <CLASSID>-<SEQ>-V1|V2-B|W.<ext>."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

SRC = Path("data/dataset/ft-DB-heic")
MAP_CSV = Path("data/rename_map.csv")
CODES_CSV = Path("data/class_codes.csv")
PATTERN = [("V1", "W"), ("V1", "B"), ("V2", "W"), ("V2", "B")]
FIELDS = ["new_name", "original_name", "capture_order", "class", "class_id",
          "instance", "view", "background"]


def main(apply: bool) -> None:
    with open(CODES_CSV, encoding="utf-8") as f:
        class_id = {r["class_name"]: int(r["class_id"]) for r in csv.DictReader(f)}
    with open(MAP_CSV, encoding="utf-8") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: int(r["capture_order"]))

    unknown = {r["class"] for r in rows} - set(class_id)
    assert not unknown, f"classes fora do class_codes.csv: {unknown}"
    missing = [r["new_name"] for r in rows if not (SRC / r["new_name"]).exists()]
    assert not missing, f"arquivos ausentes: {missing[:5]}"

    counts = defaultdict(int)
    for r in rows:
        counts[r["class"]] += 1
    for cls, n in counts.items():
        assert n % 4 == 0, f"{cls}: {n} fotos não é múltiplo de 4 (4 fotos por instância)"

    plan, seen = [], defaultdict(int)
    for r in rows:
        cls = r["class"]
        k = seen[cls]
        seen[cls] += 1
        inst, (view, bg) = k // 4 + 1, PATTERN[k % 4]
        ext = Path(r["new_name"]).suffix.lower()
        new = f"{class_id[cls]}-{inst:02d}-{view}-{bg}{ext}"
        plan.append((r, new, inst, view, bg))
    assert len({p[1] for p in plan}) == len(plan), "nomes novos duplicados"

    unchanged = sum(1 for r, new, *_ in plan if r["new_name"] == new)
    print(f"{len(plan)} arquivos | classes: {dict(sorted(class_id.items(), key=lambda x: x[1]))}")
    print(f"nomes que já estão corretos: {unchanged}")
    if not apply:
        print("nada foi renomeado (dry-run)")
        return

    # renomeio em duas fases (os nomes novos podem colidir com nomes atuais)
    tmp = []
    for i, (r, *_rest) in enumerate(plan):
        t = SRC / f"__tmp_{i:04d}{Path(r['new_name']).suffix}"
        (SRC / r["new_name"]).rename(t)
        tmp.append(t)
    with open(MAP_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        for t, (r, new, inst, view, bg) in zip(tmp, plan):
            t.rename(SRC / new)
            w.writerow([new, r["original_name"], r["capture_order"], r["class"],
                        class_id[r["class"]], inst, view, bg])
    print("renomeado; mapa atualizado em", MAP_CSV)


if __name__ == "__main__":
    main("--apply" in sys.argv)
