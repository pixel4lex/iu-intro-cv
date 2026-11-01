# Измерения: кадры курса (синтетические)

Все числа получены CLI docscan.py; команды приведены в конце. Время зависит от машины.

## Шум

| Кадр | Свет (заполнить для своих) | σ |
| --- | --- | --- |
| desk.jpg | кадр курса | 0.99 |
| corner.jpg | кадр курса | 2.22 |
| tiles.jpg | кадр курса | 1.73 |
| plain.jpg | кадр курса | 0.99 |
| nosheet.jpg | кадр курса | 1.73 |

| Добавлено σ | Оценка | σ фильтра | Остаток измерен | Предсказан |
| --- | --- | --- | --- | --- |
| 5 | 5.44 | 1.53 | 0.92 | 0.92 |
| 10 | 10.38 | 2.93 | 0.96 | 0.96 |
| 25 | 24.71 | 3.0 | 2.34 | 2.35 |

## Края

| Кадр | Настройка | Медиана | lo / hi | Края % | Отрезки |
| --- | --- | --- | --- | --- | --- |
| desk.jpg | median | 106.0 | [71, 140] | 0.39 | 9 |
| desk.jpg | noclose | 101.0 | [67, 134] | 3.92 | 100 |
| desk.jpg | fixed | 106.0 | [50, 150] | 0.39 | 9 |
| plain.jpg | median | 191.0 | [127, 254] | 0.0 | 0 |
| plain.jpg | noclose | 191.0 | [127, 254] | 0.11 | 6 |
| plain.jpg | fixed | 191.0 | [50, 150] | 0.39 | 8 |
| corner.jpg | median | 117.0 | [78, 155] | 0.43 | 6 |
| corner.jpg | noclose | 111.0 | [74, 147] | 1.56 | 27 |
| corner.jpg | fixed | 117.0 | [50, 150] | 0.43 | 6 |
| tiles.jpg | median | 139.0 | [93, 184] | 1.46 | 57 |
| tiles.jpg | noclose | 138.0 | [92, 183] | 2.35 | 88 |
| tiles.jpg | fixed | 139.0 | [50, 150] | 2.04 | 79 |

## Eval: median

| Кадр | Лист | Contour IoU | Hough IoU | Hough успех/20 | Auto IoU / путь | мс C / H / A |
| --- | --- | --- | --- | --- | --- | --- |
| corner.jpg | True | 0.0 | 0.995 | 20 | 0.995 / hough | 8.3 / 18.1 / 19.0 |
| desk.jpg | True | 0.994 | 0.998 | 20 | 0.994 / contour | 9.0 / 18.1 / 9.2 |
| nosheet.jpg | False | False | False | 20 | False / None | 8.8 / 19.5 / 20.0 |
| plain.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 7.7 / 7.9 / 8.3 |
| tiles.jpg | True | 0.98 | 0.996 | 18 | 0.98 / contour | 9.6 / 20.3 / 9.1 |

## Eval: fixed

| Кадр | Лист | Contour IoU | Hough IoU | Hough успех/20 | Auto IoU / путь | мс C / H / A |
| --- | --- | --- | --- | --- | --- | --- |
| corner.jpg | True | 0.0 | 0.995 | 20 | 0.995 / hough | 7.2 / 16.5 / 17.6 |
| desk.jpg | True | 0.994 | 0.998 | 20 | 0.994 / contour | 9.3 / 16.4 / 9.0 |
| nosheet.jpg | False | False | False | 20 | False / None | 9.1 / 20.2 / 19.0 |
| plain.jpg | True | 0.989 | 0.994 | 20 | 0.989 / contour | 10.4 / 20.1 / 12.1 |
| tiles.jpg | True | 0.98 | 0.0 | 4 | 0.98 / contour | 9.8 / 22.5 / 8.8 |

## Eval: noclose

| Кадр | Лист | Contour IoU | Hough IoU | Hough успех/20 | Auto IoU / путь | мс C / H / A |
| --- | --- | --- | --- | --- | --- | --- |
| corner.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 7.6 / 20.2 / 20.3 |
| desk.jpg | True | 0.989 | 0.0 | 0 | 0.989 / contour | 10.7 / 29.3 / 11.0 |
| nosheet.jpg | False | False | False | 20 | False / None | 10.7 / 26.9 / 30.2 |
| plain.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 7.8 / 10.7 / 10.0 |
| tiles.jpg | True | 0.982 | 0.0 | 8 | 0.982 / contour | 9.0 / 23.9 / 10.0 |

## Сводка

| Пороги | Метод | IoU ≥ 0.9 | Средний IoU | Негативные отклонены | Среднее мс |
| --- | --- | --- | --- | --- | --- |
| median | contour | 2/4 | 0.493 | 1/1 | 8.7 |
| median | hough | 3/4 | 0.747 | 1/1 | 16.8 |
| median | auto | 3/4 | 0.742 | 1/1 | 13.1 |
| fixed | contour | 3/4 | 0.741 | 1/1 | 9.2 |
| fixed | hough | 3/4 | 0.747 | 1/1 | 19.1 |
| fixed | auto | 4/4 | 0.989 | 1/1 | 13.3 |
| noclose | contour | 2/4 | 0.493 | 1/1 | 9.2 |
| noclose | hough | 0/4 | 0.0 | 1/1 | 22.2 |
| noclose | auto | 2/4 | 0.493 | 1/1 | 16.3 |

## Сканирование и тени

| Кадр | Метод | Размер W,H | Чернила % | Совпадение % |
| --- | --- | --- | --- | --- |
| corner.jpg | otsu | [773, 1093] | 30.1 | 73.0 |
| corner.jpg | adaptive | [773, 1093] | 9.64 | 93.2 |
| corner.jpg | flat | [773, 1093] | 8.63 | 94.0 |

## Бинаризация L3

| Метод | Чернила % | Совпадение % |
| --- | --- | --- |
| otsu | 51.1 | 56.8 |
| adaptive | 9.04 | 98.8 |
| flat | 7.92 | 99.9 |

## Видео курса (с чтением, отрисовкой и записью)

| Метод | Кадры | FPS | Лист % | Медиана мс |
| --- | --- | --- | --- | --- |
| contour | 60 | 100.7 | 75.0 | 7.2 |
| hough | 60 | 57.8 | 75.0 | 16.2 |
| auto | 60 | 83.6 | 75.0 | 8.3 |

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
python docscan.py noise sample_data/desk.jpg
python docscan.py noise sample_data/corner.jpg
python docscan.py noise sample_data/tiles.jpg
python docscan.py noise sample_data/plain.jpg
python docscan.py noise sample_data/nosheet.jpg
python docscan.py noise sample_data/desk.jpg --add-sigma 5
python docscan.py noise sample_data/desk.jpg --add-sigma 10
python docscan.py noise sample_data/desk.jpg --add-sigma 25
python docscan.py edges sample_data/desk.jpg -o 'out\sample\desk_edges_median.png'
python docscan.py edges sample_data/desk.jpg --close 0 -o 'out\sample\desk_edges_noclose.png'
python docscan.py edges sample_data/desk.jpg --canny 50,150 -o 'out\sample\desk_edges_fixed.png'
python docscan.py edges sample_data/plain.jpg -o 'out\sample\plain_edges_median.png'
python docscan.py edges sample_data/plain.jpg --close 0 -o 'out\sample\plain_edges_noclose.png'
python docscan.py edges sample_data/plain.jpg --canny 50,150 -o 'out\sample\plain_edges_fixed.png'
python docscan.py edges sample_data/corner.jpg -o 'out\sample\corner_edges_median.png'
python docscan.py edges sample_data/corner.jpg --close 0 -o 'out\sample\corner_edges_noclose.png'
python docscan.py edges sample_data/corner.jpg --canny 50,150 -o 'out\sample\corner_edges_fixed.png'
python docscan.py edges sample_data/tiles.jpg -o 'out\sample\tiles_edges_median.png'
python docscan.py edges sample_data/tiles.jpg --close 0 -o 'out\sample\tiles_edges_noclose.png'
python docscan.py edges sample_data/tiles.jpg --canny 50,150 -o 'out\sample\tiles_edges_fixed.png'
python docscan.py eval sample_data --ann sample_data/corners.json --seeds 20 --csv 'out\sample\eval_median.csv' --overlays 'out\sample\eval_median'
python docscan.py eval sample_data --ann sample_data/corners.json --seeds 20 --canny 50,150 --csv 'out\sample\eval_fixed.csv' --overlays 'out\sample\eval_fixed'
python docscan.py eval sample_data --ann sample_data/corners.json --seeds 20 --close 0 --csv 'out\sample\eval_noclose.csv' --overlays 'out\sample\eval_noclose'
python docscan.py scan sample_data/corner.jpg --canny 50,150 --binarize otsu -o 'out\sample\corner_scan.jpg' --bw 'out\sample\corner_bw_otsu.png' --gt sample_data/page-gt.png
python docscan.py scan sample_data/corner.jpg --canny 50,150 --binarize adaptive -o 'out\sample\corner_scan.jpg' --bw 'out\sample\corner_bw_adaptive.png' --gt sample_data/page-gt.png
python docscan.py scan sample_data/corner.jpg --canny 50,150 --binarize flat -o 'out\sample\corner_scan.jpg' --bw 'out\sample\corner_bw_flat.png' --gt sample_data/page-gt.png
python docscan.py scan sample_data/plain.jpg --canny 50,150 -o 'out\sample\plain_scan.jpg' --bw 'out\sample\plain_bw.png'
python docscan.py binarize '..\..\lectures\L03-color-histograms\demo\text-lamp.png' --gt '..\..\lectures\L03-color-histograms\demo\text-gt.png' -o 'out\sample\lamp.png'
python docscan.py video --source sample_data/clip.mp4 --seconds 0 --no-window --method contour --save 'out\sample\video_contour.mp4'
python docscan.py video --source sample_data/clip.mp4 --seconds 0 --no-window --method hough --save 'out\sample\video_hough.mp4'
python docscan.py video --source sample_data/clip.mp4 --seconds 0 --no-window --method auto --save 'out\sample\video_auto.mp4'
```
