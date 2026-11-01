# Живая камера

Все три запуска используют источник 0, медианные пороги, по 10 секунд. Исходные числа и точные аргументы приведены ниже в JSON и командах.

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
python docscan.py video --source 0 --method contour --canny auto --seconds 10
python docscan.py video --source 0 --method hough --canny auto --seconds 10
python docscan.py video --source 0 --method auto --canny auto --seconds 10 --save out/video.mp4
```
