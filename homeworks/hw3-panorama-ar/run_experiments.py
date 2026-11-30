"""Повторяет измерения отчёта, результаты и покадровые данные пишет в out/."""
import json
import platform
from pathlib import Path

import cv2
import numpy as np

from panorama import ar_video, dlt, read_image, stitch, write_image


def save_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False), encoding='utf-8')


def panorama_experiment(name, paths, anchor=0):
    images = [read_image(p) for p in paths]
    image, pairs = stitch(images, seed=0, anchor=anchor)
    folder = Path('out') / name
    write_image(folder / 'panorama.png', image)
    # Stitcher используется только здесь, для сравнения.
    cv2.setRNGSeed(0)
    status, library = cv2.Stitcher_create().stitch(images)
    result = dict(shape=list(image.shape), pairs=pairs, stitcher_status=int(status))
    if status == cv2.Stitcher_OK:
        write_image(folder / 'stitcher.png', library)
        result['stitcher_shape'] = list(library.shape)
    save_json(folder / 'panorama.json', result)
    return result


def video_experiment(name, folder, source, alpha):
    trace = []
    output = Path('out') / name / ('ar_alpha_%s.mp4' % alpha)
    result = ar_video(read_image(folder / 'reference.png'), read_image(folder / 'texture.png'),
                      source, output=output, alpha=alpha, seed=0, trace=trace)
    save_json(output.with_suffix('.json'), dict(summary=result, frames=trace))
    return result, trace


def corner_rms(trace, start, stop, field):
    # RMS евклидова перемещения угла между соседними кадрами.
    # Через пропущенные кадры разности не считаем.
    steps = []
    for a, b in zip(trace, trace[1:]):
        if start <= a['frame'] and b['frame'] < stop and a['tracked'] and b['tracked']:
            steps.append(np.asarray(b[field]) - np.asarray(a[field]))
    if not steps:
        return None
    return float(np.sqrt(np.mean(np.sum(np.asarray(steps) ** 2, axis=2))))


def main():
    # Одинаковый режим для всех примеров. FPS включает чтение и запись видео.
    cv2.setNumThreads(1)
    result = dict(environment=dict(python=platform.python_version(), opencv=cv2.__version__,
                                   numpy=np.__version__, platform=platform.platform(),
                                   opencv_threads=cv2.getNumThreads()),
                  parameters=dict(detector='sift', ratio=0.75, threshold=3, iterations=500,
                                  seed=0, alpha=0.4, opacity=0.8), samples={})
    for name in ['case1', 'case2', 'case3']:
        folder = Path('sample_data') / name
        data = json.loads((folder / 'correspondences.json').read_text(encoding='utf-8'))
        src, dst = np.float64(data['src']), np.float64(data['dst'])
        mine = dlt(src, dst)
        library, _ = cv2.findHomography(src, dst, method=0)
        delta = float(np.linalg.norm(mine / mine[2, 2] - library / library[2, 2]))
        panorama = panorama_experiment(name, [folder / ('frame%d.png' % i) for i in range(4)])
        video, _ = video_experiment(name, folder, folder / 'clip.mp4', 0.4)
        result['samples'][name] = dict(dlt_frobenius=delta, panorama=panorama, ar=video)
        print(name, 'DLT:', delta, 'AR:', video, flush=True)

    save_json('out/measurements.json', result)


if __name__ == '__main__':
    main()
