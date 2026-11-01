# Измерения на записи камеры

Источник: `out/video.mp4`. FPS обработки файла не равен FPS живой камеры.

| Метод | Кадры | FPS | Лист % | Медиана мс | Разрешение |
| --- | --- | --- | --- | --- | --- |
| contour | 301 | 145.1 | 0.0 | 6.3 | 640 × 480 |
| hough | 301 | 56.6 | 67.1 | 16.7 | 640 × 480 |
| auto | 301 | 56.9 | 67.1 | 16.8 | 640 × 480 |

## Окружение

```json
{
  "python": "3.14.7 (tags/v3.14.7:823f032, Aug  5 2026, 10:51:32) [MSC v.1944 64 bit (AMD64)]",
  "opencv": "4.14.0",
  "numpy": "2.5.3",
  "platform": "Windows-11-10.0.26300-SP0",
  "processor": "AMD64 Family 25 Model 116 Stepping 1, AuthenticAMD"
}
```

## Команды

```bash
python docscan.py video --source out/video.mp4 --seconds 0 --no-window --method contour --canny 50,150
python docscan.py video --source out/video.mp4 --seconds 0 --no-window --method hough --canny 50,150
python docscan.py video --source out/video.mp4 --seconds 0 --no-window --method auto --canny 50,150
```
