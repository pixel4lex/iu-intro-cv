"""Resize YOUR 1.JPG / 01.jpg ... 18.jpg before annotation; preserve originals."""
import argparse
from pathlib import Path

import cv2

import docscan as ds


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="folder with 1.JPG / 01.jpg ... 18.jpg")
    args = parser.parse_args()
    destination = Path(__file__).resolve().parent / "data"
    names = [f"{i:02}.jpg" for i in range(1, 19)]
    sources = {}
    for path in args.source.iterdir():
        if path.is_file() and path.suffix.lower() in (".jpg", ".jpeg", ".png") and path.stem.isdecimal():
            index = int(path.stem)
            if 1 <= index <= 18:
                if index in sources:
                    parser.error(f"два исходных файла с номером {index}")
                sources[index] = path
    missing = [name for i, name in enumerate(names, 1) if i not in sources]
    existing = [name for name in names if (destination / name).exists()]
    if missing:
        parser.error("нет исходных фотографий: " + ", ".join(missing))
    if existing or (destination / "corners.json").exists():
        parser.error("data уже содержит фото или разметку: изменение размера после разметки запрещено")
    encoded = []
    for i, name in enumerate(names, 1):
        image = ds.imread(str(sources[i]))
        h, w = image.shape[:2]
        scale = min(1.0, 2000 / max(h, w))
        if scale < 1:
            image = cv2.resize(image, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)
        for quality in range(90, 19, -5):
            ok, buffer = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, quality])
            if ok and buffer.nbytes <= 1_000_000:
                break
        else:
            parser.error(f"не удалось сжать {name} до 1 МБ")
        encoded.append((name, buffer, image.shape))
    destination.mkdir(exist_ok=True)
    for name, buffer, shape in encoded:
        buffer.tofile(str(destination / name))
        print(f"{name}: {shape[1]} x {shape[0]}, {buffer.nbytes} bytes")


if __name__ == "__main__":
    main()
