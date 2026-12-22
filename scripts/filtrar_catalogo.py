import gzip
import json
from pathlib import Path

ORIGEM = Path("data/off.csv.gz")
DESTINO = Path("data/catalogo_brasil.jsonl")
PARCIAL = DESTINO.with_suffix(".parcial")
QUANTIDADE = 5000


def main() -> None:
    candidatos = []
    with gzip.open(ORIGEM, "rt", encoding="utf-8") as arquivo:
        colunas = next(arquivo).rstrip("\n").split("\t")
        for linha in arquivo:
            if "en:brazil" not in linha:
                continue
            produto = dict(zip(colunas, linha.rstrip("\n").split("\t"), strict=True))
            vendido_no_brasil = "en:brazil" in produto["countries_tags"].split(",")
            codigo_brasileiro = produto["code"].startswith(("789", "790"))
            nome = produto["product_name"].strip()
            if vendido_no_brasil and codigo_brasileiro and nome:
                candidatos.append(produto)

    print(f"{len(candidatos)} produtos brasileiros com nome")
    candidatos.sort(key=lambda p: float(p["unique_scans_n"] or 0), reverse=True)
    escolhidos = candidatos[:QUANTIDADE]

    with PARCIAL.open("w", encoding="utf-8") as arquivo:
        for produto in escolhidos:
            item = {
                "codigo": produto["code"],
                "nome": produto["product_name"].strip(),
                "marca": produto["brands"] or None,
                "categoria": produto["main_category_en"].split(":")[-1] or None,
            }
            arquivo.write(json.dumps(item, ensure_ascii=False) + "\n")

    PARCIAL.rename(DESTINO)
    print(f"Pronto: {len(escolhidos)} produtos salvos em {DESTINO}")


if __name__ == "__main__":
    main()
