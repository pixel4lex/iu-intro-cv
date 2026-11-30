"""Проверка собственной съёмки из data/, исходные файлы не изменяются."""
from pathlib import Path
import hashlib
import json

import cv2
import numpy as np

from panorama import read_image, write_image, dlt, image_corners, ar_video, stitch
from run_experiments import panorama_experiment, corner_rms, save_json


def smaller(image, longest):
    h, w = image.shape[:2]
    scale = min(1, longest / max(h, w))
    return cv2.resize(image, (round(w * scale), round(h * scale)), interpolation=cv2.INTER_AREA)


def measure_stable_segment(result):
    # Выбор по сырой траектории, до сравнения двух alpha.
    raw = json.loads(Path('out/own_ar/alpha_1.0.json').read_text(encoding='utf-8'))['frames']
    candidates = []
    for start in range(len(raw) - 9):
        segment = raw[start:start + 10]
        if all(r['tracked'] for r in segment):
            centers = np.array([r['raw_corners'] for r in segment]).mean(axis=1)
            span = float(np.linalg.norm(np.ptp(centers, axis=0)))
            candidates.append((span, start))
    if not candidates:
        raise ValueError('Нет десяти подряд кадров с найденной целью для оценки дрожания')
    span, start = min(candidates)
    result['stable_selection'] = dict(frames=[start, start + 9], centroid_span_px=span,
                                      criterion='minimum centroid bounding-box diagonal over 10 tracked frames')
    for summary in result['ar']:
        path = Path('out/own_ar/alpha_%s.json' % summary['alpha'])
        data = json.loads(path.read_text(encoding='utf-8'))
        trace = data['frames']
        summary.update(initial_frames=[0, 39],
                       initial_rms_raw_px=summary.get('initial_rms_raw_px', summary['jitter_raw_px']),
                       initial_rms_smooth_px=summary.get('initial_rms_smooth_px', summary['jitter_smooth_px']),
                       stationary_frames=[start, start + 9], stationary_tracked=10,
                       jitter_raw_px=corner_rms(trace, start, start + 10, 'raw_corners'),
                       jitter_smooth_px=corner_rms(trace, start, start + 10, 'smooth_corners'))
        data['summary'] = summary
        save_json(path, data)
    save_json('out/own_measurements.json', result)


def main():
    cv2.setNumThreads(1)
    prepared = Path('data/prepared')
    result = dict(parameters=dict(detector='sift', ratio=0.75, threshold=3,
                                  iterations=500, seed=0, panorama_max_side=1280,
                                  video_max_side=640, opacity=0.8), inputs={})
    for path in sorted(Path('data').glob('*')):
        if path.suffix.lower() in ['.jpg', '.mov', '.png']:
            result['inputs'][path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    for name, suffix in [('rotation', '_1'), ('parallax', '')]:
        paths = []
        for i in range(1, 6):
            path = prepared / name / ('frame%d.png' % i)
            write_image(path, smaller(read_image('data/%d%s.jpg' % (i, suffix)), 1280))
            paths.append(path)
        if name == 'rotation':
            try:
                stitch([read_image(p) for p in paths], anchor=2)
                result['rotation_all_five'] = dict(status='ok')
            except ValueError as error:
                result['rotation_all_five'] = dict(status='failed', reason=str(error))
            # Четыре соседних кадра с меньшим суммарным углом обзора.
            paths = paths[1:]
        result[name] = panorama_experiment('own_' + name, paths, anchor=1 if name == 'rotation' else 2)
        result[name]['files'] = [str(p) for p in paths]
        for filename in ['panorama', 'stitcher']:
            path = Path('out/own_' + name) / (filename + '.png')
            if path.exists():
                write_image(path.with_name(filename + '_preview.jpg'), smaller(read_image(path), 1600))
        print(name, result[name], flush=True)
        save_json('out/own_measurements.json', result)

    # Углы обложки отмечены на превью исходника размером 576x768.
    # Убираем стол из опоры: текстура должна покрывать именно обложку.
    photo = read_image('data/photo.jpg')
    points = np.float64([[70, 102], [490, 104], [494, 701], [71, 701]]) / 0.3
    target = np.zeros((640, 448, 3), np.uint8)
    H = dlt(points, image_corners(target))
    reference = cv2.warpPerspective(photo, H, (448, 640))
    write_image(prepared / 'reference.png', reference)
    texture = read_image('data/texture.png')
    write_image(prepared / 'texture.png', texture)
    result['reference_corners_original'] = points.tolist()
    cap = cv2.VideoCapture('data/video.MOV')
    if not cap.isOpened():
        raise ValueError('Не удалось открыть data/video.MOV')
    fps = cap.get(cv2.CAP_PROP_FPS)
    result['video'] = dict(original_size=[int(cap.get(3)), int(cap.get(4))], fps=fps)
    writer = None
    count = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = smaller(frame, 640)
            if writer is None:
                writer = cv2.VideoWriter(str(prepared / 'video.mp4'),
                                        cv2.VideoWriter_fourcc(*'mp4v'), fps,
                                        (frame.shape[1], frame.shape[0]))
                if not writer.isOpened():
                    raise ValueError('Не удалось создать видео')
                result['video']['prepared_size'] = [frame.shape[1], frame.shape[0]]
            writer.write(frame)
            count += 1
    finally:
        cap.release()
        if writer is not None:
            writer.release()
    result['video']['frames'] = count
    result['ar'] = []
    for alpha in [1.0, 0.4]:
        trace = []
        output = 'out/own_ar/alpha_%s.mp4' % alpha
        summary = ar_video(reference, texture, prepared / 'video.mp4', output,
                           alpha=alpha, seed=0, trace=trace)
        summary.update(alpha=alpha, stationary_frames=[0, 39],
                       jitter_raw_px=corner_rms(trace, 0, 40, 'raw_corners'),
                       jitter_smooth_px=corner_rms(trace, 0, 40, 'smooth_corners'),
                       stationary_tracked=sum(r['tracked'] for r in trace[:40]),
                       lost_frames=[r['frame'] for r in trace if not r['tracked']])
        save_json(Path(output).with_suffix('.json'), dict(summary=summary, frames=trace))
        result['ar'].append(summary)
        save_json('out/own_measurements.json', result)
        print('AR', summary, flush=True)
        cap = cv2.VideoCapture(output)
        for i in range(count):
            ok, frame = cap.read()
            if not ok:
                break
            if alpha == 0.4 and i in [20, 460]:
                write_image('out/own_ar/alpha_%s_frame%d.png' % (alpha, i), frame)
        cap.release()

    measure_stable_segment(result)


if __name__ == '__main__':
    main()
