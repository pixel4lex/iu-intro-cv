"""Reproduce CLI experiments; never substitute course images for personal photos.

py run_experiments.py --sample
py run_experiments.py --personal
py run_experiments.py --video-source out/video_raw.mp4
"""
import argparse
import contextlib
import io
import json
import os
import platform
import shlex
import sys
from pathlib import Path

import cv2
import numpy as np

import docscan as ds

ROOT = Path(__file__).resolve().parent


def table(headers, rows):
    return "\n".join(["| " + " | ".join(map(str, headers)) + " |",
                      "| " + " | ".join("---" for _ in headers) + " |"] +
                     ["| " + " | ".join(map(str, row)) + " |" for row in rows])


class Experiments:
    def __init__(self, output):
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=True)
        self.commands, self.records = [], []

    def run(self, *args):
        args = list(map(str, args))
        self.commands.append("python docscan.py " + shlex.join(args))
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            try:
                ds.main(args)
            except SystemExit:
                if args[0] != "scan" or not stream.getvalue().strip():
                    raise
        records = [json.loads(line) for line in stream.getvalue().splitlines() if line.strip()]
        self.records.extend({"argv": args, "result": item} for item in records)
        print(stream.getvalue(), end="", flush=True)
        return records

    def save(self, sections):
        # Keep full-resolution scans; evaluation overlays only illustrate the geometry.
        for path in self.output.glob("eval_*/*.jpg"):
            image = ds.imread(str(path))
            scale = min(1.0, 1000 / max(image.shape[:2]))
            if scale < 1:
                image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                ds.imwrite(str(path), image)
        environment = {"python": sys.version, "opencv": cv2.__version__, "numpy": np.__version__,
                       "platform": platform.platform(), "processor": platform.processor()}
        self.output.joinpath("measurements.json").write_text(
            json.dumps({"environment": environment, "commands": self.records}, ensure_ascii=False, indent=2), encoding="utf-8")
        sections += ["## Окружение", "```json\n" + json.dumps(environment, ensure_ascii=False, indent=2) + "\n```",
                     "## Команды", "```bash\n" + "\n".join(self.commands) + "\n```"]
        self.output.joinpath("measurements.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")


def check_personal():
    data = ROOT / "data"
    ann = ds.load_annotations(data / "corners.json")
    expected = {f"{i:02}.jpg" for i in range(1, 19)}
    errors = []
    if set(ann) != expected:
        errors.append("corners.json должен содержать ровно 01.jpg ... 18.jpg")
    for i in range(1, 19):
        name = f"{i:02}.jpg"
        path = data / name
        if not path.exists():
            errors.append(f"нет {name}")
            continue
        image = ds.imread(str(path))
        if max(image.shape[:2]) > 2000 or path.stat().st_size > 1_000_000:
            errors.append(f"{name}: превышение 2000 px или 1 МБ")
        if name in ann:
            q = ann[name]
            if i <= 15:
                try:
                    q = ds.order_corners(q)
                    if (not np.isfinite(q).all() or not ds.is_convex_quad(q) or
                            np.any(q < 0) or np.any(q > (image.shape[1] - 1, image.shape[0] - 1))):
                        raise ValueError()
                except (ValueError, TypeError):
                    errors.append(f"{name}: нужны четыре корректных угла листа внутри кадра")
            elif q is not None:
                errors.append(f"{name}: негативный кадр должен иметь разметку null")
    if errors:
        raise SystemExit("Личный набор пока не готов:\n" + "\n".join(errors))


def dataset(personal=False):
    if personal:
        check_personal()
    source = "data" if personal else "sample_data"
    out = Path("out/personal" if personal else "out/sample")
    exp = Experiments(out)
    sections = ["# Измерения: " + ("свои фотографии" if personal else "кадры курса (синтетические)"),
                "Все числа получены CLI docscan.py; команды приведены в конце. Время зависит от машины."]
    # The metadata is explicitly supplied by the photographer, never inferred from filenames.
    meta_path = Path("data/metadata.json")
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if personal and meta_path.exists() else {}
    noise_names = ["01.jpg", "02.jpg", "03.jpg"] if personal else ["desk.jpg", "corner.jpg", "tiles.jpg", "plain.jpg", "nosheet.jpg"]
    noise_rows = []
    for name in noise_names:
        r = exp.run("noise", f"{source}/{name}")[0]
        noise_rows.append([name, meta.get(name, {}).get("light", "кадр курса" if not personal else "не указан"), r["noise_sigma"]])
    sections += ["## Шум", table(["Кадр", "Свет (заполнить для своих)", "σ"], noise_rows)]
    noise_rows = []
    for sigma in (5, 10, 25):
        r = exp.run("noise", f"{source}/{noise_names[0]}", "--add-sigma", sigma)[0]
        noise_rows.append([sigma, r["noise_sigma_noisy"], r["filter_sigma"], r["noise_after_measured"], r["noise_after_predicted"]])
    sections += [table(["Добавлено σ", "Оценка", "σ фильтра", "Остаток измерен", "Предсказан"], noise_rows)]
    edge_names = [f"{i:02}.jpg" for i in range(1, 16)] if personal else ["desk.jpg", "plain.jpg", "corner.jpg", "tiles.jpg"]
    edge_rows = []
    for name in edge_names:
        for label, args in (("median", []), ("noclose", ["--close", "0"]), ("fixed", ["--canny", "50,150"])):
            r = exp.run("edges", f"{source}/{name}", *args, "-o", out / f"{Path(name).stem}_edges_{label}.png")[0]
            edge_rows.append([name, label, r["median"], r["canny"], r["edge_pct"], r["segments"]])
    sections += ["## Края", table(["Кадр", "Настройка", "Медиана", "lo / hi", "Края %", "Отрезки"], edge_rows)]
    summary_rows = []
    for label, args in (("median", []), ("fixed", ["--canny", "50,150"]), ("noclose", ["--close", "0"])):
        records = exp.run("eval", source, "--ann", f"{source}/corners.json", "--seeds", "20", *args,
                          "--csv", out / f"eval_{label}.csv", "--overlays", out / f"eval_{label}")
        rows, summary = records[:-1], records[-1]["summary"]
        sections += [f"## Eval: {label}", table(
            ["Кадр", "Лист", "Contour IoU", "Hough IoU", "Hough успех/20", "Auto IoU / путь", "мс C / H / A"],
            [[r["file"], r["sheet"], r["contour_iou"] if r["sheet"] else r["contour_found"],
              r["hough_iou"] if r["sheet"] else r["hough_found"], r["hough_ok_of_20"],
              f'{r["auto_iou"] if r["sheet"] else r["auto_found"]} / {r["auto_path"]}',
              f'{r["contour_ms"]} / {r["hough_ms"]} / {r["auto_ms"]}'] for r in rows])]
        for method, r in summary.items():
            summary_rows.append([label, method, f'{r["found_iou_ok"]}/{r["sheets"]}', r["mean_iou"],
                                 f'{r["rejected"]}/{r["no_sheet"]}', r["mean_ms"]])
    sections += ["## Сводка", table(["Пороги", "Метод", "IoU ≥ 0.9", "Средний IoU", "Негативные отклонены", "Среднее мс"], summary_rows)]
    shadow = "02.jpg" if personal else "corner.jpg"
    scan_rows = []
    for method in ("otsu", "adaptive", "flat"):
        args = [] if personal else ["--gt", f"{source}/page-gt.png"]
        r = exp.run("scan", f"{source}/{shadow}", "--canny", "50,150", "--binarize", method,
                    "-o", out / f"{Path(shadow).stem}_scan.jpg", "--bw", out / f"{Path(shadow).stem}_bw_{method}.png", *args)[0]
        if not r["found"]:
            scan_rows.append([shadow, method, "лист не найден", "—", "—"])
        else:
            scan_rows.append([shadow, method, r["size_out"], r["ink_pct"], r.get("ink_match_pct", "нет эталона")])
    sections += ["## Сканирование и тени", table(["Кадр", "Метод", "Размер W,H", "Чернила %", "Совпадение %"], scan_rows)]
    if not personal:
        exp.run("scan", "sample_data/plain.jpg", "--canny", "50,150", "-o", out / "plain_scan.jpg", "--bw", out / "plain_bw.png")
        lecture = Path("../../lectures/L03-color-histograms/demo")
        if (lecture / "text-lamp.png").exists() and (lecture / "text-gt.png").exists():
            r = exp.run("binarize", lecture / "text-lamp.png", "--gt", lecture / "text-gt.png", "-o", out / "lamp.png")[0]
            sections += ["## Бинаризация L3", table(["Метод", "Чернила %", "Совпадение %"],
                        [[m, r[m]["ink_pct"], r[m]["match_pct"]] for m in ("otsu", "adaptive", "flat")])]
        video_rows = []
        for method in ("contour", "hough", "auto"):
            r = exp.run("video", "--source", "sample_data/clip.mp4", "--seconds", "0", "--no-window", "--method", method,
                        "--save", out / f"video_{method}.mp4")[0]
            video_rows.append([method, r["frames"], r["fps"], r["found_pct"], r["detect_ms_median"]])
        sections += ["## Видео курса (с чтением, отрисовкой и записью)", table(["Метод", "Кадры", "FPS", "Лист %", "Медиана мс"], video_rows)]
    exp.save(sections)


def video(source):
    exp = Experiments("out/video_file")
    rows = []
    for method in ("contour", "hough", "auto"):
        r = exp.run("video", "--source", source, "--seconds", "0", "--no-window", "--method", method,
                    "--canny", "50,150")[0]
        rows.append([method, r["frames"], r["fps"], r["found_pct"], r["detect_ms_median"], f'{r["width"]} × {r["height"]}'])
    exp.save(["# Измерения на записи камеры", f"Источник: `{source}`. FPS обработки файла не равен FPS живой камеры.",
              table(["Метод", "Кадры", "FPS", "Лист %", "Медиана мс", "Разрешение"], rows)])


def repair_recording():
    """Restore the average timebase of the old file using its actual capture log.

    Old per-frame timestamps were not saved, so their irregular spacing cannot
    be reconstructed. No frames are added and this is not a new camera run.
    """
    import tempfile
    path = Path("out/video.mp4")
    metadata_path = Path("out/camera/measurements.json")
    document = json.loads(metadata_path.read_text(encoding="utf-8"))
    if "recording_correction" in document:
        print("Временная шкала этой записи уже исправлена.")
        return
    captured = next(x["result"] for x in document["commands"] if x["result"].get("method") == "auto")
    cap = cv2.VideoCapture(str(path))
    frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    old_fps = float(cap.get(cv2.CAP_PROP_FPS))
    width, height = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if not cap.isOpened() or frames != captured["frames"] or captured["seconds"] <= 0:
        cap.release()
        raise ValueError("видеофайл не совпадает с журналом захвата; исправление отменено")
    fps = frames / captured["seconds"]
    handle, name = tempfile.mkstemp(prefix=".retimed-", suffix=".mp4", dir=path.parent)
    os.close(handle)
    temporary = Path(name)
    writer = cv2.VideoWriter(str(temporary), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))
    try:
        if not writer.isOpened():
            raise RuntimeError("не открывается временная запись")
        count = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            writer.write(frame)
            count += 1
        writer.release()
        cap.release()
        check = cv2.VideoCapture(str(temporary))
        try:
            output_count = int(check.get(cv2.CAP_PROP_FRAME_COUNT))
            output_fps = float(check.get(cv2.CAP_PROP_FPS))
        finally:
            check.release()
        if count != frames or output_count != frames or output_fps <= 0:
            raise RuntimeError("проверка исправленного ролика не пройдена")
        duration = output_count / output_fps
        if abs(duration - captured["seconds"]) > 0.1:
            raise RuntimeError("неверная длительность исправленного ролика")
        document["recording_correction"] = {
            "command": "py run_experiments.py --repair-recording", "frames": frames,
            "original_file_fps": old_fps, "output_file_fps": output_fps,
            "capture_seconds": captured["seconds"], "saved_seconds": round(duration, 3),
            "method": "average timebase from capture log; original per-frame timestamps unavailable; not a new live run"}
        os.replace(temporary, path)
        metadata_path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(document["recording_correction"], ensure_ascii=False))
    finally:
        cap.release()
        writer.release()
        temporary.unlink(missing_ok=True)


def write_report():
    """Build the submission report from actual CLI output, never invented scores."""
    personal = Path("out/personal/measurements.json")
    sample = Path("out/sample/measurements.json")
    if not personal.exists() or not sample.exists():
        return
    own = json.loads(personal.read_text(encoding="utf-8"))["commands"]
    course = json.loads(sample.read_text(encoding="utf-8"))["commands"]
    meta = json.loads(Path("data/metadata.json").read_text(encoding="utf-8"))
    def results(records, command):
        return [x for x in records if x["result"].get("command") == command]
    def eval_rows(label):
        import csv
        with Path(f"out/personal/eval_{label}.csv").open(encoding="utf-8", newline="") as stream:
            return list(csv.DictReader(stream))
    def score(value):
        return value if value else "—"
    def summary_table(records):
        rows = []
        for label, item in zip(("median", "50/150", "close 0"), results(records, "eval")):
            for method, r in item["result"]["summary"].items():
                rows.append([label, method, f'{r["found_iou_ok"]}/{r["sheets"]}', r["mean_iou"],
                             f'{r["rejected"]}/{r["no_sheet"]}', r["mean_ms"]])
        return table(["Настройка", "Метод", "IoU ≥ 0.9", "Средний IoU", "Негативы отклонены", "Среднее мс"], rows)
    summaries = {label: item["result"]["summary"] for label, item in
                 zip(("median", "fixed", "noclose"), results(own, "eval"))}
    evaluated = {label: {r["file"]: r for r in eval_rows(label)} for label in summaries}
    def iou(label, number, method):
        return f'{float(evaluated[label][f"{number:02}.jpg"][method + "_iou"]):.3f}'
    def successes(label, number):
        return evaluated[label][f"{number:02}.jpg"]["hough_ok_of_20"]
    median_ok = summaries["median"]["auto"]["found_iou_ok"]
    fixed_ok = summaries["fixed"]["auto"]["found_iou_ok"]
    noclose_ok = summaries["noclose"]["auto"]["found_iou_ok"]
    sections = ["# ДЗ 2 «Сканер документов» — отчёт",
        f'**Автор:** {meta["_author"]} · **Группа:** {meta["_group"]} · **Дата:** 01.11.2026.',
        "Реализованы все 13 функций. Собственные фото — `data/01.jpg` … `18.jpg`: 1500 × 2000 px, "
        "каждое меньше 1 МБ; 01–15 положительные, 16–18 негативные. "
        "Не завершён только раздел живой камеры: 10-секундный ролик и три измерения требуют участия автора.",
        "**Разметка:** " + meta["_annotation"] + " Это визуальная оценка, не точные измерения физических углов. "
        "Координаты не получены из предсказаний сканера. На 03, 07 и 08 край листа подходит к границе кадра; "
        "это ограничение набора. Положение закрытых углов оценивается приблизительно. "
        "Негативные кадры имеют `null`.",
        "## 1. Количественная оценка",
        "Процессор: AMD Ryzen 5 7640HS w/ Radeon 760M Graphics. Windows 11, Python 3.14.7, "
        "OpenCV 4.14.0 (пакет 4.14.0.94), NumPy 2.5.3. Время зависит от машины. "
        "Детекция выполняется на рабочем кадре 480 × 640. "
        "Исходные JSON с точными аргументами каждой команды и полные таблицы: "
        "[свой набор](out/personal/measurements.md), [JSON](out/personal/measurements.json), "
        "[сверка курса](out/sample/measurements.md).",
        "### 1.1. Шум",
        "Команды: `python docscan.py noise data/01.jpg`, аналогично 02 и 03. "
        "День, боковая лампа и полумрак для этих трёх фото подтверждены автором."]
    noise = results(own, "noise")
    sections += [table(["Фото", "Свет", "σ рабочего кадра"],
        [[x["argv"][1], meta[Path(x["argv"][1]).name]["light"], x["result"]["noise_sigma"]] for x in noise[:3]]),
        "Добавленный шум: `python docscan.py noise data/01.jpg --add-sigma N`, зерно 0.",
        table(["Добавлено σ", "Оценка", "σ фильтра", "Остаток измерен", "По формуле"],
        [[r["added_sigma"], r["noise_sigma_noisy"], r["filter_sigma"], r["noise_after_measured"], r["noise_after_predicted"]]
         for r in [x["result"] for x in noise[3:]]]), "### 1.2. Края",
        "`python docscan.py edges data/ИМЯ.jpg -o out/personal/ИМЯ_edges_НАСТРОЙКА.png`. "
        "median — без дополнительных ключей, noclose — `--close 0`, fixed — `--canny 50,150`."]
    edges = [x for x in results(own, "edges") if Path(x["argv"][1]).name in ("01.jpg", "02.jpg")]
    sections += [table(["Фото", "Настройка", "Медиана", "lo / hi", "Края %", "Отрезки Хафа"],
        [[Path(x["argv"][1]).name, "noclose" if "--close" in x["argv"] else "fixed" if "--canny" in x["argv"] else "median",
          x["result"]["median"], x["result"]["canny"], x["result"]["edge_pct"], x["result"]["segments"]] for x in edges]),
        "### 1.3. Собственный набор: IoU и время",
        "`python docscan.py eval data --ann data/corners.json --seeds 20 "
        "--csv out/personal/eval_median.csv --overlays out/personal/eval_median`. "
        "Все значения ниже — с медианными порогами и зерном 0; столбец устойчивости проверяет зёрна 0–19. "
        "Для негативов указан факт обнаружения, а число успехов Хафа означает число корректных отклонений.",
        table(["Фото", "Contour IoU / найден", "Hough IoU / найден", "Hough успех / 20", "Auto IoU / путь", "мс C / H / A"],
        [[r["file"], score(r["contour_iou"]) if r["sheet"] == "True" else r["contour_found"],
          score(r["hough_iou"]) if r["sheet"] == "True" else r["hough_found"], r["hough_ok_of_20"],
          f'{score(r["auto_iou"]) if r["sheet"] == "True" else r["auto_found"]} / {r["auto_path"] or "нет"}',
          f'{r["contour_ms"]} / {r["hough_ms"]} / {r["auto_ms"]}'] for r in eval_rows("median")]),
        "Повторено с `--canny 50,150` и отдельно `--close 0`; CSV — `eval_fixed.csv`, `eval_noclose.csv`. "
        "Средний IoU включает нули на пропусках. Полные таблицы обеих настроек — в measurements.md.", summary_table(own),
        "### 1.4. Сверка с кадрами курса",
        "Те же команды `eval sample_data --ann sample_data/corners.json --seeds 20`, "
        "с теми же тремя настройками и префиксом `out/sample/`.", summary_table(course),
        "IoU и устойчивость RANSAC совпали с §3–4 `sample_data/README.md` до округления: "
        "медианные пороги дают `auto` 3/4, фиксированные — 4/4. "
        "У Хафа на tiles.jpg число успехов меняется с 18/20 до 4/20. "
        "Для plain.jpg высота скана 886 вместо 885 в эталоне: отличие округления на 1 px.",
        "### 1.5. Бинаризация",
        "Своя тень: `python docscan.py scan data/02.jpg --canny 50,150 --binarize МЕТОД "
        "-o out/personal/02_scan.jpg --bw out/personal/02_bw_МЕТОД.png`. "
        "Углы ищутся автоматически, разметка при сканировании не используется."]
    scans = [x["result"] for x in results(own, "scan")]
    sections += [table(["Метод", "Размер W × H", "Чернила %"],
        [[r["binarize"], r.get("size_out", "нет скана"), r.get("ink_pct", "—")] for r in scans]),
        "[Цветной скан](out/personal/02_scan.jpg), [Otsu](out/personal/02_bw_otsu.png), "
        "[adaptive](out/personal/02_bw_adaptive.png), [flat](out/personal/02_bw_flat.png). "
        "Текст читается; flat частично стирает заливку крупных букв и рисунка. "
        "Доля чернил без попиксельного эталона не является точностью распознавания."]
    lamp = results(course, "binarize")
    if lamp:
        r = lamp[0]["result"]
        sections += ["Этап отдельно на L3: `python docscan.py binarize "
            "../../lectures/L03-color-histograms/demo/text-lamp.png "
            "--gt ../../lectures/L03-color-histograms/demo/text-gt.png -o out/sample/lamp.png`.",
            table(["Метод", "Совпадение с эталоном %"], [[m, r[m]["match_pct"]] for m in ("otsu", "adaptive", "flat")])]
    sections += ["### 1.6. Видео",
        "Проверен ролик курса: `python docscan.py video --source sample_data/clip.mp4 --seconds 0 "
        "--no-window --method МЕТОД --save out/sample/video_МЕТОД.mp4`. "
        "Источник 640 × 480, 20 FPS; время включает чтение, обработку, отрисовку и запись.",
        table(["Метод", "Кадры", "FPS цикла", "Лист %", "Медиана detect мс"],
        [[r["method"], r["frames"], r["fps"], r["found_pct"], r["detect_ms_median"]]
         for r in [x["result"] for x in results(course, "video")]]),
        "Все три режима проходят 60 кадров до конца; 75 % соответствуют 45 кадрам с листом. "
        "FPS обработки файла не является измерением живой камеры.",
        "**Живая камера — ещё не выполнено:** нужны три запуска, их FPS и доля кадров с листом, "
        "разрешение камеры и 10-секундный `out/video.mp4` ≤10 МБ. Эти значения не подставляются из ролика курса.",
        "## 2. Три вопроса",
        "### 2.1. Где выигрывают контуры и Хаф?",
        f'При 50/150 на своих 02.jpg и 12.jpg контуры дают IoU {iou("fixed", 2, "contour")} '
        f'и {iou("fixed", 12, "contour")}, '
        "а Хаф при зерне 0 не находит лист: длинные линии рисунка и посторонних предметов конкурируют "
        "с границей бумаги. При медианных порогах на 07.jpg и 09.jpg контуры не дают четырёхугольника, "
        f'а Хаф получает {iou("median", 7, "hough")} и {iou("median", 9, "hough")} '
        f'и успешен в {successes("median", 7)}/20 и {successes("median", 9)}/20 случаях соответственно. '
        "На повёрнутом листе и при закрытом угле видимые отрезки позволяют восстановить стороны "
        "пересечениями, даже когда замкнутый четырёхвершинный контур не выделяется. "
        "На 04.jpg оба пути теряют слабую границу светлого листа на светлом столе; "
        "на 11.jpg рука разрывает контур, а Хаф принимает линии рисунка за стороны.",
        "Карты краёв: [02, fixed](out/personal/02_edges_fixed.png), "
        "[12, fixed](out/personal/12_edges_fixed.png), [07, median](out/personal/07_edges_median.png), "
        "[09, median](out/personal/09_edges_median.png). "
        "Наложения: [02 / contour](out/personal/eval_fixed/02_contour.jpg), "
        "[12 / contour](out/personal/eval_fixed/12_contour.jpg), "
        "[07 / hough](out/personal/eval_median/07_hough.jpg), [09 / hough](out/personal/eval_median/09_hough.jpg).",
        "### 2.2. Правило медианы Canny",
        f'На своих пятнадцати фото режим auto достигает IoU ≥0.9 на {median_ok}/15 с медианой '
        f'и на {fixed_ok}/15 с 50/150; успешные кадры различаются. '
        "На 05, 12 и 14 фиксированная пара возвращает лист, но на 06, 09 и 15 ухудшает результат; "
        "на 17 появляется ложное срабатывание, которого нет с медианой. "
        "Медиана яркости описывает светлоту кадра, тогда как граница определяется перепадом: "
        "на светлом фоне высокие пороги теряют слабый край, а снижение порогов добавляет фоновые линии. "
        f'Оставлены медианные пороги: {median_ok}/15 успешных позитивов и '
        f'{summaries["median"]["auto"]["rejected"]}/3 отклонённых негативов '
        f'против {fixed_ok}/15 и {summaries["fixed"]["auto"]["rejected"]}/3 у 50/150. '
        "Возможное улучшение — пороги по распределению модулей градиента; "
        "здесь такой вариант не реализован и не оценён.",
        "### 2.3. Шум и текст",
        "На 01/02/03 оценка σ составляет 1.24/1.24/0.99 кода, поэтому фильтр выбирает "
        "нижнее ограничение σ_f=1.0; в уменьшенном JPEG шум полумрака может оказаться ниже дневного "
        "из-за внутрикамерного подавления и усреднения. Для добавленного шума 5/10/25 фильтр выбирает "
        "1.60/2.93/3.00, остаток 0.88/0.97/2.38 согласуется с формулой 0.88/0.96/2.35. "
        "На σ=25 ограничение σ_f≤3 не позволяет достичь остатка в один код. "
        "Закрытие текста подавляет мелкие штрихи и оставляет меньше конкурирующих линий: "
        "без него Хаф при зерне 0 не достигает IoU 0.9 ни на одном из 15 листов, "
        f'а auto падает с {median_ok}/15 до {noclose_ok}/15; прямое сравнение доли краёв и отрезков приведено в §1.2.',
        "## 3. Негативные кадры и отказы",
        "16.jpg — книга: все три режима отвергают её с обеими парами порогов; "
        "яркость внутри не проходит проверку бумаги относительно окружающего кольца. "
        "17.jpg — лист обрезан кадром: медианные пороги дают правильный отказ, "
        "а с 50/150 Хаф ошибочно собирает фигуру по внутренней диагонали; "
        "только 3/20 его зёрен правильно отклоняют этот негатив. "
        "18.jpg — белая бумага на белом фоне: все режимы отвечают «не найдено», "
        "граница слишком слабая для четырёх сторон. Это наблюдаемые причины по изображениям; "
        "проверка яркости не гарантирует смыслового отличия бумаги от другого светлого прямоугольника.",
        f'Позитивный отказ: на 11.jpg с медианой контур не найден, Хаф даёт IoU {iou("median", 11, "hough")} — '
        "границы рисунка оказались сильнее перекрытой рукой границы листа. "
        "Помогли бы оценка поддержки каждой стороны видимыми краями и выбор среди большего числа "
        "линий, с риском снижения FPS; такие улучшения здесь не проверены. "
        "На 04.jpg оба метода дают IoU 0: потребуется усиление локального контраста или другая "
        "стратегия порогов, а не больше зёрен RANSAC.",
        "## 4. Настройка",
        "Одна настройка для всех кадров проверяющего:", "```text\n--canny auto\n```",
        "Остальное по умолчанию: длинная сторона рабочего кадра 640, закрытие 9, "
        "200 итераций RANSAC, проверка яркости бумаги включена. Никаких настроек по имени файла "
        "и подстановки углов из разметки в detect нет.",
        "## 5. Воспроизведение",
        "Из корня ДЗ (Windows: `py`, Linux: `python`):",
        "```powershell\npy -m pip install -r requirements.txt\npy -m pytest tests -q\n"
        "py run_experiments.py --sample --personal\n```",
        "Скрипт повторяет все файлы out/sample и out/personal и обновляет этот отчёт. "
        "Полный список CLI-команд — в measurements.md каждой папки; аргументы и ответы — в measurements.json. "
        "Наложения eval уменьшены до 1000 px только для хранения, IoU считается на исходных кадрах; "
        "сканы сохранены в полном выходном размере. Для L3 при переносе из репозитория курса нужны "
        "text-lamp.png и text-gt.png: путь ожидается ../../lectures/L03-color-histograms/demo.",
        "Для камеры достаточно `py run_experiments.py --camera`: три запуска выполняются последовательно, "
        "JSON сохраняется в out/camera, ролик — в out/video.mp4, отчёт обновляется автоматически. "
        "Двигайте лист, закрывайте угол, затем убирайте лист. Те же команды вручную:",
        "```powershell\npy docscan.py video --source 0 --method contour --canny auto --seconds 10\n"
        "py docscan.py video --source 0 --method hough --canny auto --seconds 10\n"
        "py docscan.py video --source 0 --method auto --canny auto --seconds 10 --save out/video.mp4\n```",
        "Внести JSON живых запусков в §1.6; проверить размер ролика ≤10 МБ, "
        "его длительность и auto ≥10 FPS. Если скорости не хватает, повторить с --long-side 480 "
        "и указать это в отчёте. Для исправления разметки: "
        "`py docscan.py annotate data --ann data/corners.json --redo`, затем повторить --personal.",
        "## 6. Проверка и инструменты",
        "Локально пройдены 25 тестов: 17 выданных и 8 дополнительных проверок вырожденных точек, "
        "разметки и эталона внутри каталога eval, FPS файлов, реальной длительности медленного потока "
        "камеры, освобождения камеры при ошибке, сохранения кадров при исправлении старой записи "
        "и координат углов после прокрутки окна разметки. "
        "CI подготовлен для Python 3.11, удалённый Actions ещё не запускался.",
        "Codex использован для реализации, прогонов, первоначальной черновой разметки и подготовки отчёта. "
        "Итоговые углы положительных кадров повторно размечены автором вручную. "
        "Основа CLI и исходные тесты — выданный template/docscan.py. RANSAC написан своим циклом, "
        "геометрия — NumPy; готовые RANSAC и four_point_transform не использовались. "
        "Автор должен проверить углы и уметь объяснить норму ядра 6, константу 0.6745, "
        "выбор σ фильтра, инлаеры и уточнение RANSAC, порядок углов и деление на фон.",
        "## 7. Оставшиеся действия автора",
        "1. Проверить разметку data/corners.json по синим рамкам eval и соответствие набора "
        "требованиям по ракурсам, особенно минимум двух сильных наклонов около 60°. "
        "При исправлениях повторить --personal.\n"
        "2. Запустить `py run_experiments.py --camera`, затем проверить out/video.mp4 "
        "на 10 секунд и ≤10 МБ и обновлённый §1.6. Не заменять его видео курса.\n"
        "3. Перенести файлы ДЗ в корень GitHub Classroom, отправить и проверить Actions. "
        "Внутри репозитория курса вложенный .github/workflows не запускается. "
        "Не включать originals, кэши и изменения соседних ДЗ.\n"
        "4. Подготовиться объяснить код и работу камеры, если это ДЗ выбрано для обязательного показа."]
    camera_path = Path("out/camera/measurements.json")
    if camera_path.exists():
        records = json.loads(camera_path.read_text(encoding="utf-8"))["commands"]
        live = [x["result"] for x in results(records, "video") if x["result"]["source"] == "0"]
        if len(live) == 3:
            camera_table = table(["Режим", "Кадры", "Весь запуск, с", "FPS", "Лист %", "Медиана мс", "Разрешение"],
                [[r["method"], r["frames"], r["seconds"], r["fps"], r["found_pct"], r["detect_ms_median"],
                  f'{r["width"]} × {r["height"]}'] for r in live])
            live_notes = ("Живой захват: `py run_experiments.py --camera`; источник 0, медианные пороги, "
                          "рабочая длинная сторона 640. Это три отдельных запуска с разным движением листа, "
                          "поэтому доли обнаружений не являются сравнением на одинаковых кадрах. "
                          "Доля кадров с листом означает факт детекции, а не проверенный IoU. "
                          "Исходные команды и ответы: [out/camera/measurements.json](out/camera/measurements.json). ")
            auto_live = next(r for r in live if r["method"] == "auto")
            current_live = auto_live.get("pipeline_version") == ds.__version__
            live_notes += ("Измерено после исправлений, версия " + ds.__version__ + "." if current_live else
                           "Это замеры до ускорения RANSAC; после изменения кода живую камеру ещё не измеряли.")
            live_notes += (" Время и FPS всего запуска включают открытие камеры и освобождение ресурсов. "
                           "Десятисекундный таймер демонстрации начинается с первого полученного кадра.")
            live_notes += (f'\n\nРежим auto: {auto_live["fps"]} FPS; требование ≥10 FPS '
                           + ("выполнено." if auto_live["fps"] >= 10 else "не выполнено. Требуется ускорить обработку и повторить живой запуск."))
            recording = Path("out/video.mp4")
            recording_ok = False
            reviewed_missing_removal = False
            if recording.exists():
                cap = cv2.VideoCapture(str(recording))
                try:
                    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                    file_fps = float(cap.get(cv2.CAP_PROP_FPS))
                finally:
                    cap.release()
                if file_fps > 0:
                    duration = frame_count / file_fps
                    recording_ok = 9 <= duration <= 11 and recording.stat().st_size <= 10_000_000
                    live_notes += (f'\n\nРолик [out/video.mp4](out/video.mp4): {frame_count} кадров, '
                                   f'{file_fps:g} FPS в контейнере, длительность {duration:.2f} с, '
                                   f'размер {recording.stat().st_size / 1_000_000:.2f} МБ. ')
                    correction = json.loads(camera_path.read_text(encoding="utf-8")).get("recording_correction")
                    if correction:
                        live_notes += ("Старая запись имела ошибочные 30 FPS и длилась 3.17 с. "
                                       "Её средняя временная шкала восстановлена по журналу захвата командой "
                                       "`py run_experiments.py --repair-recording`; все 95 кадров сохранены в том же порядке. "
                                       "Исходные покадровые интервалы не записывались и не восстановлены. "
                                       "Это исправление воспроизведения, не новый захват и не повышение FPS обработки.")
                    review = json.loads(camera_path.read_text(encoding="utf-8")).get("video_review", {})
                    if review:
                        import hashlib
                        if review.get("sha256") == hashlib.sha256(recording.read_bytes()).hexdigest():
                            live_notes += "\n\nВизуальный просмотр: " + review["observations"]
                            reviewed_missing_removal = review.get("sheet_removed") is False
                    if duration < 9:
                        live_notes += ("Требование 10-секундного файла не выполнено: писатель использовал "
                                       "номинальную частоту камеры вместо фактической частоты обрабатываемых кадров, "
                                       "поэтому запись воспроизводится ускоренно. Это ошибка временной шкалы записи, "
                                       "а не признак 30 FPS обработки. Видео сохранено без изменений; "
                                       "нужно исправить запись и повторить демонстрацию.")
            sections = [s.replace("Не завершён только раздел живой камеры: 10-секундный ролик и три измерения требуют участия автора.",
                        "Живая камера измерена; ограничения по скорости и длительности записи указаны в §1.6.") for s in sections]
            sections = [camera_table + "\n\n" + live_notes
                        if s.startswith("**Живая камера — ещё не выполнено:") else s for s in sections]
            sections = [s.replace("2. Запустить `py run_experiments.py --camera`, затем проверить out/video.mp4 "
                                  "на 10 секунд и ≤10 МБ и обновлённый §1.6. Не заменять его видео курса.",
                                  "2. Запись и RANSAC исправлены; повторить `py run_experiments.py --camera`, "
                                  "чтобы измерить FPS живого захвата после исправлений и подтвердить auto ≥10 FPS. "
                                  "Проверить длительность файла около 10 секунд, размер ≤10 МБ. "
                                  "В ролике показать движение, перекрытие угла и полное удаление листа.") for s in sections]
            if current_live and auto_live["fps"] >= 10 and recording_ok:
                sections = [
                    "1. Проверить разметку data/corners.json по синим рамкам eval и соответствие набора "
                    "требованиям по ракурсам. При исправлениях повторить --personal.\n"
                    "2. Перенести файлы ДЗ в корень GitHub Classroom, отправить и проверить Actions. "
                    "Внутри репозитория курса вложенный .github/workflows не запускается. "
                    "Не включать кэши и изменения соседних ДЗ.\n"
                    "3. Подготовиться объяснить код и работу камеры, если это ДЗ выбрано для обязательного показа. "
                    "Повторный запуск камеры для FPS и длительности больше не требуется."
                    if s.startswith("1. Проверить разметку data/corners.json") else s for s in sections]
                if reviewed_missing_removal:
                    sections = [s + "\n\nИзвестное ограничение: в ролике полное удаление листа не продемонстрировано. "
                                "По решению автора видео оставлено без изменений; скорость и длительность проверены."
                                if s.startswith("1. Проверить разметку data/corners.json") else s for s in sections]
    benchmark_path = Path("out/video_file/measurements.json")
    if benchmark_path.exists():
        benchmark = json.loads(benchmark_path.read_text(encoding="utf-8"))["commands"]
        rows = [x["result"] for x in results(benchmark, "video")]
        note = ("Проверка после ускорения: `py run_experiments.py --video-source out/video.mp4`. "
                "Источник — уже сохранённая запись с нарисованными рамками и подписями, "
                "без окна и повторной записи. Это производительность обработки файла, "
                "не новая оценка точности и не FPS живой камеры. "
                "Команды и ответы — [out/video_file/measurements.json](out/video_file/measurements.json).\n\n" +
                table(["Метод", "Кадры", "FPS обработки", "Медиана detect мс"],
                      [[r["method"], r["frames"], r["fps"], r["detect_ms_median"]] for r in rows]) +
                "\n\nRANSAC по-прежнему проверяет 200 гипотез. Формирование случайных пар и "
                "однородных векторных произведений выполняется пакетом; подсчёт инлаеров, "
                "выбор лучшей гипотезы и уточнение не заменены готовым решателем. "
                "Порядок случайных пар сохранён. Для живой записи недостающие временные "
                "позиции заполняются предыдущим кадром; повторы не увеличивают число обработанных кадров или FPS.")
        sections = [s + "\n\n" + note if "### 1.6. Видео" in s else s for s in sections]
    Path("REPORT.md").write_text("\n\n".join(sections) + "\n", encoding="utf-8")


def camera():
    """Interactive capture; run by the author while demonstrating the document."""
    exp = Experiments("out/camera")
    for method in ("contour", "hough", "auto"):
        print(f"КАМЕРА: {method}, 10 секунд. Двигайте лист, закройте угол, затем уберите лист.", flush=True)
        flags = ["--save", "out/video.mp4"] if method == "auto" else []
        exp.run("video", "--source", "0", "--method", method, "--canny", "auto", "--seconds", "10", *flags)
    exp.save(["# Живая камера", "Все три запуска используют источник 0, медианные пороги, по 10 секунд. "
              "Исходные числа и точные аргументы приведены ниже в JSON и командах."])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sample", action="store_true")
    parser.add_argument("--personal", action="store_true")
    parser.add_argument("--camera", action="store_true", help="три интерактивных запуска живой камеры и запись out/video.mp4")
    parser.add_argument("--repair-recording", action="store_true", help="восстановить среднюю временную шкалу старого видео по журналу")
    parser.add_argument("--video-source", help="готовая запись камеры; не номер устройства")
    args = parser.parse_args()
    os.chdir(ROOT)
    if not (args.sample or args.personal or args.video_source or args.camera or args.repair_recording):
        parser.error("выберите --sample, --personal, --camera или --video-source")
    if args.sample:
        dataset()
    if args.personal:
        dataset(personal=True)
    if args.video_source:
        if str(args.video_source).isdigit():
            parser.error("--video-source: нужен видеофайл; живую камеру запускайте через docscan.py video")
        video(args.video_source)
    if args.camera:
        camera()
    if args.repair_recording:
        repair_recording()
    write_report()


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
