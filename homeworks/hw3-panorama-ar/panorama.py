# -*- coding: utf-8 -*-
"""Панорама и плоская AR: свой DLT, RANSAC и feather blending."""
import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np


def read_image(path):
    image = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError('Не удалось прочитать изображение: ' + str(path))
    return image


def write_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, encoded = cv2.imencode(path.suffix, image)
    if not ok:
        raise ValueError('Ошибка кодирования: ' + str(path))
    encoded.tofile(path)


def normalize_points(points):
    """Нормализация Хартли: центроид 0, среднее расстояние sqrt(2)."""
    points = np.asarray(points, np.float64).reshape(-1, 2)
    if len(points) == 0 or not np.isfinite(points).all():
        raise ValueError('Нужны конечные координаты точек')
    center = points.mean(axis=0)
    distance = np.linalg.norm(points - center, axis=1).mean()
    if distance < 1e-12:
        raise ValueError('Все точки совпадают')
    scale = np.sqrt(2) / distance
    T = np.array([[scale, 0, -scale * center[0]],
                  [0, scale, -scale * center[1]], [0, 0, 1]])
    return (points - center) * scale, T


def dlt(src, dst):
    """Нормализованный DLT; H отображает src в dst, H[2,2]=1."""
    src = np.asarray(src, np.float64).reshape(-1, 2)
    dst = np.asarray(dst, np.float64).reshape(-1, 2)
    if len(src) != len(dst) or len(src) < 4:
        raise ValueError('DLT требует хотя бы четыре пары')
    a, T_src = normalize_points(src)
    b, T_dst = normalize_points(dst)
    A = np.zeros((2 * len(a), 9))
    for i, ((x, y), (u, v)) in enumerate(zip(a, b)):
        A[2*i] = [-x, -y, -1, 0, 0, 0, u*x, u*y, u]
        A[2*i+1] = [0, 0, 0, -x, -y, -1, v*x, v*y, v]
    # При четырёх парах нужна полная V: последняя строка задаёт ядро A.
    _, values, Vt = np.linalg.svd(A, full_matrices=len(a) == 4)
    if np.sum(values > values[0] * 1e-10) < 8:
        raise ValueError('Вырожденные соответствия')
    H_norm = Vt[-1].reshape(3, 3)
    if np.linalg.matrix_rank(H_norm) < 3:
        raise ValueError('Вырожденная гомография')
    H = np.linalg.inv(T_dst) @ H_norm @ T_src
    if not np.isfinite(H).all() or abs(H[2, 2]) < 1e-12:
        raise ValueError('Не удалось нормировать гомографию')
    return H / H[2, 2]


def project(points, H):
    points = np.asarray(points, np.float64).reshape(-1, 2)
    q = np.column_stack([points, np.ones(len(points))]) @ np.asarray(H).T
    valid = np.abs(q[:, 2]) > 1e-12
    out = np.full((len(points), 2), np.inf)
    out[valid] = q[valid, :2] / q[valid, 2:3]
    return out


def ransac_homography(src, dst, threshold=3.0, iterations=500, seed=0):
    """Свой цикл RANSAC, свой DLT, маска инлаеров в исходном порядке."""
    src = np.asarray(src, np.float64).reshape(-1, 2)
    dst = np.asarray(dst, np.float64).reshape(-1, 2)
    if len(src) != len(dst) or len(src) < 4:
        raise ValueError('RANSAC требует хотя бы четыре пары')
    if not np.isfinite(src).all() or not np.isfinite(dst).all():
        raise ValueError('Неконечные координаты')
    if threshold <= 0 or iterations < 1:
        raise ValueError('Порог и число итераций должны быть положительными')
    rng = np.random.default_rng(seed)
    best_H, best_mask = None, np.zeros(len(src), dtype=bool)
    best_error = np.inf
    limit = iterations
    for step in range(iterations):
        if step >= limit:
            break
        indices = rng.choice(len(src), 4, replace=False)
        try:
            H = dlt(src[indices], dst[indices])
        except (ValueError, np.linalg.LinAlgError):
            continue
        errors = np.linalg.norm(project(src, H) - dst, axis=1)
        mask = errors <= threshold
        count = int(mask.sum())
        error = errors[mask].mean() if count else np.inf
        if count > best_mask.sum() or (count == best_mask.sum() and error < best_error):
            best_H, best_mask, best_error = H, mask, error
            # Вероятность хотя бы одной чистой выборки: 99.9 %.
            probability = (count / len(src)) ** 4
            if probability == 1:
                limit = step + 1
            elif probability > 0:
                limit = min(limit, int(np.ceil(np.log(0.001) / np.log1p(-probability))))
    if best_H is None or best_mask.sum() < 4:
        raise ValueError('Не найдена гомография с четырьмя инлаерами')
    # Уточняем модель всеми инлаерами, затем пересчитываем маску.
    for _ in range(5):
        try:
            H = dlt(src[best_mask], dst[best_mask])
        except (ValueError, np.linalg.LinAlgError):
            break
        mask = np.linalg.norm(project(src, H) - dst, axis=1) <= threshold
        if mask.sum() < 4:
            break
        same = np.array_equal(mask, best_mask)
        best_H, best_mask = H, mask
        if same:
            break
    return best_H, best_mask


def match_points(image1, image2, detector='sift', ratio=0.75):
    """SIFT/ORB и ratio test; вернуть две согласованные Nx2 матрицы."""
    if not 0 < ratio < 1:
        raise ValueError('ratio должен быть между 0 и 1')
    if detector == 'sift':
        feature = cv2.SIFT_create()
        norm = cv2.NORM_L2
    elif detector == 'orb':
        feature = cv2.ORB_create(nfeatures=3000)
        norm = cv2.NORM_HAMMING
    else:
        raise ValueError('Детектор должен быть sift или orb')
    gray1 = cv2.cvtColor(image1, cv2.COLOR_BGR2GRAY) if image1.ndim == 3 else image1
    gray2 = cv2.cvtColor(image2, cv2.COLOR_BGR2GRAY) if image2.ndim == 3 else image2
    k1, d1 = feature.detectAndCompute(gray1, None)
    k2, d2 = feature.detectAndCompute(gray2, None)
    if d1 is None or d2 is None or len(d2) < 2:
        raise ValueError('Недостаточно признаков')
    pairs = cv2.BFMatcher(norm).knnMatch(d1, d2, k=2)
    good = [p[0] for p in pairs if len(p) == 2 and p[0].distance < ratio * p[1].distance]
    if len(good) < 4:
        raise ValueError('После ratio test осталось меньше четырёх матчей')
    return (np.float64([k1[m.queryIdx].pt for m in good]),
            np.float64([k2[m.trainIdx].pt for m in good]))


def image_corners(image):
    h, w = image.shape[:2]
    return np.float64([[0, 0], [w-1, 0], [w-1, h-1], [0, h-1]])


def feather_blend(images, transforms):
    """H_i: кадр i → система первого кадра; чёрный цвет не означает пустоту."""
    if len(images) == 0 or len(images) != len(transforms):
        raise ValueError('Для каждого кадра нужна гомография')
    corners = []
    for image, H in zip(images, transforms):
        p = image_corners(image)
        denominator = np.column_stack([p, np.ones(4)]) @ np.asarray(H)[2]
        if not (np.all(denominator > 1e-12) or np.all(denominator < -1e-12)):
            raise ValueError('Кадр пересекает проективную бесконечность')
        corners.append(project(p, H))
    corners = np.concatenate(corners)
    if not np.isfinite(corners).all():
        raise ValueError('Неконечные границы холста')
    # Убираем только погрешность около целых координат.
    corners = np.where(np.abs(corners - np.round(corners)) < 1e-7,
                       np.round(corners), corners)
    left, top = np.floor(corners.min(axis=0)).astype(int)
    right, bottom = np.ceil(corners.max(axis=0)).astype(int)
    width, height = int(right - left + 1), int(bottom - top + 1)
    if width <= 0 or height <= 0 or width * height > 50_000_000:
        raise ValueError('Слишком большой или пустой холст: проверьте H')
    shift = np.float64([[1, 0, -left], [0, 1, -top], [0, 0, 1]])
    total = np.zeros((height, width, 3), np.float32)
    weights = np.zeros((height, width), np.float32)
    for image, H in zip(images, transforms):
        h, w = image.shape[:2]
        mask = np.ones((h, w), np.uint8)
        # Нулевая рамка нужна, чтобы расстояние до края было конечным.
        padded = np.pad(mask, 1)
        weight = cv2.distanceTransform(padded, cv2.DIST_L2, 3)[1:-1, 1:-1]
        M = shift @ H
        coverage = cv2.warpPerspective(mask, M, (width, height), flags=cv2.INTER_NEAREST)
        warped_weight = cv2.warpPerspective(weight, M, (width, height)) * coverage
        weighted = image.astype(np.float32) * weight[:, :, None]
        warped = cv2.warpPerspective(weighted, M, (width, height))
        total += warped * coverage[:, :, None]
        weights += warped_weight
    result = total / np.maximum(weights[:, :, None], 1e-12)
    return np.clip(np.rint(result), 0, 255).astype(np.uint8), shift


def smooth_homography(previous, current, corners, alpha=0.4):
    """EMA проекций углов: alpha=1 означает текущий кадр без сглаживания."""
    if not 0 < alpha <= 1:
        raise ValueError('alpha должна быть в (0, 1]')
    current_corners = project(corners, current)
    if previous is None or alpha == 1:
        return dlt(corners, current_corners)
    old_corners = project(corners, previous)
    return dlt(corners, (1 - alpha) * old_corners + alpha * current_corners)


def overlay(frame, texture, H, opacity=0.8):
    """H переводит углы texture в координаты кадра."""
    if not 0 <= opacity <= 1:
        raise ValueError('opacity должна быть в [0, 1]')
    size = (frame.shape[1], frame.shape[0])
    warped = cv2.warpPerspective(texture.astype(np.float32), H, size)
    mask = cv2.warpPerspective(np.ones(texture.shape[:2], np.float32), H, size)
    # warped уже содержит множитель покрытия на границе текстуры.
    result = frame.astype(np.float32) * (1 - opacity * mask[:, :, None]) + opacity * warped
    return np.clip(np.rint(result), 0, 255).astype(np.uint8)


def stitch(images, detector='sift', ratio=0.75, seed=0, anchor=0):
    if len(images) < 2:
        raise ValueError('Для панорамы нужны хотя бы два кадра')
    transforms, reports = [np.eye(3)], []
    for i in range(1, len(images)):
        a, b = match_points(images[i], images[i-1], detector, ratio)
        H, mask = ransac_homography(a, b, seed=seed)
        combined = transforms[-1] @ H
        transforms.append(combined / combined[2, 2])
        error = np.linalg.norm(project(a[mask], H) - b[mask], axis=1).mean()
        reports.append(dict(pair=[i, i-1], matches=len(a), inliers=int(mask.sum()),
                            inlier_ratio=float(mask.mean()),
                            reprojection_px=float(error)))
    # Центральная опора уменьшает растяжение для широкого угла обзора.
    if not 0 <= anchor < len(images):
        raise ValueError('Неверный номер опорного кадра')
    base = np.linalg.inv(transforms[anchor])
    transforms = [base @ H for H in transforms]
    panorama, _ = feather_blend(images, transforms)
    return panorama, reports


def ar_video(reference, texture, source, output=None, detector='sift', alpha=0.4, display=False,
             seed=0, trace=None):
    if not 0 < alpha <= 1:
        raise ValueError('alpha должна быть в (0, 1]')
    source = int(source) if str(source).isdigit() else str(source)
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise ValueError('Не удалось открыть видео/камеру')
    writer, previous, count, tracked = None, None, 0, 0
    corners = image_corners(reference)
    tex = cv2.resize(texture, (reference.shape[1], reference.shape[0]))
    started = time.perf_counter()
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            count += 1
            detail = dict(frame=count - 1, tracked=False)
            try:
                a, b = match_points(reference, frame, detector)
                H, mask = ransac_homography(a, b, seed=seed)
                if mask.sum() < 8 or mask.mean() < 0.25:
                    raise ValueError('Мало надёжных соответствий цели')
                projected = project(corners, H)
                if not np.isfinite(projected).all():
                    raise ValueError('Неконечная проекция цели')
                polygon = projected.astype(np.float32)
                area = abs(cv2.contourArea(polygon))
                if (not cv2.isContourConvex(polygon)
                        or area < 25 or area > 4 * frame.shape[0] * frame.shape[1]):
                    raise ValueError('Некорректная проекция цели')
                previous = smooth_homography(previous, H, corners, alpha)
                frame = overlay(frame, tex, previous)
                tracked += 1
                detail.update(tracked=True, matches=len(a), inliers=int(mask.sum()),
                              reprojection_px=float(np.linalg.norm(project(a[mask], H) - b[mask], axis=1).mean()),
                              raw_corners=projected.tolist(),
                              smooth_corners=project(corners, previous).tolist())
            except (ValueError, np.linalg.LinAlgError):
                previous = None  # При потере цели старую H не рисуем.
            if trace is not None:
                trace.append(detail)
            if output:
                if writer is None:
                    Path(output).parent.mkdir(parents=True, exist_ok=True)
                    fps = cap.get(cv2.CAP_PROP_FPS)
                    if not np.isfinite(fps) or fps <= 0:
                        fps = 15
                    writer = cv2.VideoWriter(str(output), cv2.VideoWriter_fourcc(*'mp4v'),
                                             fps, (frame.shape[1], frame.shape[0]))
                    if not writer.isOpened():
                        raise ValueError('Не удалось открыть выходное видео')
                writer.write(frame)
            if display:
                cv2.imshow('AR: Esc = выход', frame)
                if cv2.waitKey(1) == 27:
                    break
    finally:
        cap.release()
        if writer is not None:
            writer.release()
        if display:
            cv2.destroyAllWindows()
    elapsed = time.perf_counter() - started
    if not count:
        raise ValueError('Видео не содержит кадров')
    return dict(frames=count, tracked=tracked, tracking_ratio=tracked / count,
                fps=count / elapsed, elapsed_seconds=elapsed)


def main():
    parser = argparse.ArgumentParser(description='HW3: панорама и AR')
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('panorama')
    p.add_argument('images', nargs='+')
    p.add_argument('-o', '--output', required=True)
    p.add_argument('--detector', choices=['sift', 'orb'], default='sift')
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--anchor', type=int, default=0, help='Номер опорного кадра, начиная с нуля')
    p = sub.add_parser('dlt-check')
    p.add_argument('correspondences', help='JSON: src, dst (точные пары)')
    p = sub.add_parser('ar')
    p.add_argument('reference')
    p.add_argument('texture')
    p.add_argument('--source', required=True)
    p.add_argument('-o', '--output')
    p.add_argument('--alpha', type=float, default=0.4)
    p.add_argument('--display', action='store_true')
    p.add_argument('--detector', choices=['sift', 'orb'], default='sift')
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--metrics', help='JSON с общей статистикой и углами каждого кадра')
    args = parser.parse_args()
    if args.command == 'panorama':
        image, report = stitch([read_image(p) for p in args.images], args.detector,
                              seed=args.seed, anchor=args.anchor)
        write_image(args.output, image)
        result = dict(shape=list(image.shape), pairs=report)
    elif args.command == 'dlt-check':
        data = json.loads(Path(args.correspondences).read_text(encoding='utf-8'))
        src, dst = np.float64(data['src']), np.float64(data['dst'])
        mine = dlt(src, dst)
        library, _ = cv2.findHomography(src, dst, method=0)
        delta = float(np.linalg.norm(mine / mine[2, 2] - library / library[2, 2]))
        result = dict(frobenius=delta, passed=delta < 1e-6)
    else:
        trace = [] if args.metrics else None
        result = ar_video(read_image(args.reference), read_image(args.texture), args.source,
                          args.output, detector=args.detector, alpha=args.alpha,
                          display=args.display, seed=args.seed, trace=trace)
        if args.metrics:
            path = Path(args.metrics)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(dict(summary=result, frames=trace), indent=2,
                                       allow_nan=False), encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    main()
