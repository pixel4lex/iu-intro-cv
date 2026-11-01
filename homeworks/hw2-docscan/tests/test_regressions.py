"""Checks beyond the provided tests: honest evaluation and recorded video timing."""
import json

import cv2
import numpy as np
import pytest

import docscan as ds


def test_ransac_duplicate_points_do_not_define_a_line():
    assert ds.ransac_line(np.ones((40, 2)), iters=30) == (None, None)


def test_eval_refuses_to_silently_skip_unannotated_image(tmp_path):
    image = tmp_path / "unannotated.jpg"
    ds.imwrite(str(image), np.full((100, 100, 3), 100, np.uint8))
    ann = tmp_path / "corners.json"
    ann.write_text(json.dumps({"other.jpg": None}), encoding="utf-8")
    with pytest.raises(SystemExit, match="unannotated.jpg"):
        ds.main(["eval", str(image), "--ann", str(ann)])


def test_saved_video_preserves_source_fps_and_frame_count(tmp_path):
    source, output = tmp_path / "input.mp4", tmp_path / "output.mp4"
    writer = cv2.VideoWriter(str(source), cv2.VideoWriter_fourcc(*"mp4v"), 12.0, (160, 120))
    assert writer.isOpened()
    for _ in range(6):
        writer.write(np.full((120, 160, 3), 100, np.uint8))
    writer.release()
    stats = ds.run_video(str(source), seconds=0, show=False, save=str(output))
    cap = cv2.VideoCapture(str(output))
    try:
        assert stats["frames"] == 6 and stats["found_pct"] == 0
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT) == 6
        assert cap.get(cv2.CAP_PROP_FPS) == pytest.approx(12.0, abs=0.1)
    finally:
        cap.release()


def test_eval_directory_allows_unannotated_reference_page(tmp_path, capsys):
    image = np.full((100, 100, 3), 100, np.uint8)
    ds.imwrite(str(tmp_path / "scene.jpg"), image)
    ds.imwrite(str(tmp_path / "page-gt.png"), image)
    ann = tmp_path / "corners.json"
    ann.write_text(json.dumps({"scene.jpg": None}), encoding="utf-8")
    ds.main(["eval", str(tmp_path), "--ann", str(ann)])
    result = json.loads(capsys.readouterr().out.splitlines()[-1])
    assert result["n"] == 1 and result["summary"]["auto"]["rejected"] == 1


def test_slow_live_camera_keeps_wall_clock_duration(tmp_path, monkeypatch):
    now = [0.0]
    closed = []
    def camera_frames(source, metadata):
        metadata.update(width=160, height=120, source_fps=30.0)
        try:
            for i in range(20):
                now[0] += 0.2  # Only five genuinely captured frames per second.
                yield np.full((120, 160, 3), i * 10, np.uint8)
        finally:
            closed.append(True)
    def slow_detect(frame, method, **kw):
        now[0] += 0.05
        return None, {"path": None, "ms": 50.0}
    monkeypatch.setattr(ds, "frames_from", camera_frames)
    monkeypatch.setattr(ds, "detect", slow_detect)
    monkeypatch.setattr(ds.time, "perf_counter", lambda: now[0])
    output = tmp_path / "live.mp4"
    stats = ds.run_video("0", seconds=0, max_frames=6, show=False, save=str(output))
    cap = cv2.VideoCapture(str(output))
    try:
        assert stats["frames"] == 6  # Repeated output frames are not detections.
        duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
        assert duration == pytest.approx(1.3, abs=1 / 30)
        assert stats["saved_seconds"] == pytest.approx(duration, abs=0.01)
        assert stats["saved_frames"] > stats["frames"]
        assert closed == [True]
    finally:
        cap.release()


def test_video_releases_source_when_detection_fails(monkeypatch):
    closed = []
    def frames(source, metadata):
        try:
            yield np.zeros((120, 160, 3), np.uint8)
        finally:
            closed.append(True)
    def broken_detect(*args, **kwargs):
        raise RuntimeError("simulated failure")
    monkeypatch.setattr(ds, "frames_from", frames)
    monkeypatch.setattr(ds, "detect", broken_detect)
    with pytest.raises(RuntimeError, match="simulated failure"):
        ds.run_video("0", show=False)
    assert closed == [True]


def test_repair_old_recording_keeps_frames_and_capture_duration(tmp_path, monkeypatch):
    import run_experiments as experiments
    monkeypatch.chdir(tmp_path)
    (tmp_path / "out/camera").mkdir(parents=True)
    path = tmp_path / "out/video.mp4"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 30, (160, 120))
    assert writer.isOpened()
    for i in range(12):
        writer.write(np.full((120, 160, 3), i * 15, np.uint8))
    writer.release()
    metadata = tmp_path / "out/camera/measurements.json"
    metadata.write_text(json.dumps({"commands": [{"result": {
        "method": "auto", "frames": 12, "seconds": 1.2, "fps": 10.0}}]}), encoding="utf-8")
    experiments.repair_recording()
    cap = cv2.VideoCapture(str(path))
    try:
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT) == 12
        assert cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS) == pytest.approx(1.2, abs=0.03)
        means = []
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            means.append(frame.mean())
        assert len(means) == 12 and np.all(np.diff(means) > 5)
    finally:
        cap.release()
    saved = json.loads(metadata.read_text(encoding="utf-8"))
    assert saved["commands"][0]["result"]["fps"] == 10.0
    assert saved["recording_correction"]["original_file_fps"] == 30.0


def test_annotation_clicks_after_scroll_use_original_image_coordinates(monkeypatch):
    ui = {"step": 0, "position": 0}
    monkeypatch.setattr(cv2, "namedWindow", lambda *args: None)
    monkeypatch.setattr(cv2, "moveWindow", lambda *args: None)
    monkeypatch.setattr(cv2, "destroyAllWindows", lambda: None)
    monkeypatch.setattr(cv2, "getWindowProperty", lambda *args: 1)
    monkeypatch.setattr(cv2, "setMouseCallback", lambda title, callback: ui.update(mouse=callback))
    monkeypatch.setattr(cv2, "imshow", lambda title, frame: ui.update(shape=frame.shape))
    def trackbar(name, title, value, maximum, callback):
        ui.update(maximum=maximum, change=callback)
    def position(name, title, value):
        ui["position"] = value
        ui["change"](value)
    monkeypatch.setattr(cv2, "createTrackbar", trackbar)
    monkeypatch.setattr(cv2, "setTrackbarPos", position)
    def keyboard(delay):
        height, width = ui["shape"][:2]
        if ui["step"] == 0:
            ui["mouse"](cv2.EVENT_LBUTTONDOWN, 50, 50, 0, None)
            ui["mouse"](cv2.EVENT_LBUTTONDOWN, width - 50, 50, 0, None)
            ui["step"] += 1
            return -1
        ui["mouse"](cv2.EVENT_MOUSEWHEEL, 0, 0, (0x10000 - 120) << 16, None)
        assert ui["position"] > 0
        position("Scroll", "test", ui["maximum"])
        ui["mouse"](cv2.EVENT_LBUTTONDOWN, width - 50, height - 50, 0, None)
        ui["mouse"](cv2.EVENT_LBUTTONDOWN, 50, height - 50, 0, None)
        return 13
    monkeypatch.setattr(cv2, "waitKeyEx", keyboard)
    result = ds.pick_corners(np.zeros((2000, 1500, 3), np.uint8))
    height, width = ui["shape"][:2]
    scale = width / 1500
    expected = np.float32([[50, 50], [width - 50, 50],
                           [width - 50, height - 50 + ui["maximum"]],
                           [50, height - 50 + ui["maximum"]]]) / scale
    assert np.allclose(result, expected, atol=1)
