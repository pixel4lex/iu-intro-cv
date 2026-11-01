# Измерения: свои фотографии

Все числа получены CLI docscan.py; команды приведены в конце. Время зависит от машины.

## Шум

| Кадр | Свет (заполнить для своих) | σ |
| --- | --- | --- |
| 01.jpg | день, подтверждено автором | 1.24 |
| 02.jpg | боковая лампа, подтверждено автором | 1.24 |
| 03.jpg | полумрак, подтверждено автором | 0.99 |

| Добавлено σ | Оценка | σ фильтра | Остаток измерен | Предсказан |
| --- | --- | --- | --- | --- |
| 5 | 5.68 | 1.6 | 0.88 | 0.88 |
| 10 | 10.38 | 2.93 | 0.97 | 0.96 |
| 25 | 23.47 | 3.0 | 2.38 | 2.35 |

## Края

| Кадр | Настройка | Медиана | lo / hi | Края % | Отрезки |
| --- | --- | --- | --- | --- | --- |
| 01.jpg | median | 187.0 | [125, 248] | 1.7 | 34 |
| 01.jpg | noclose | 183.0 | [122, 243] | 5.42 | 203 |
| 01.jpg | fixed | 187.0 | [50, 150] | 2.99 | 54 |
| 02.jpg | median | 201.0 | [134, 255] | 1.77 | 35 |
| 02.jpg | noclose | 193.0 | [129, 255] | 5.06 | 193 |
| 02.jpg | fixed | 201.0 | [50, 150] | 3.57 | 75 |
| 03.jpg | median | 152.0 | [101, 202] | 2.04 | 49 |
| 03.jpg | noclose | 144.0 | [96, 191] | 5.13 | 179 |
| 03.jpg | fixed | 152.0 | [50, 150] | 2.63 | 60 |
| 04.jpg | median | 177.0 | [118, 235] | 0.6 | 6 |
| 04.jpg | noclose | 172.0 | [115, 228] | 4.09 | 161 |
| 04.jpg | fixed | 177.0 | [50, 150] | 1.15 | 22 |
| 05.jpg | median | 180.0 | [120, 239] | 0.74 | 11 |
| 05.jpg | noclose | 173.0 | [115, 230] | 4.07 | 166 |
| 05.jpg | fixed | 180.0 | [50, 150] | 1.66 | 34 |
| 06.jpg | median | 82.0 | [54, 109] | 1.12 | 25 |
| 06.jpg | noclose | 71.0 | [47, 94] | 3.8 | 159 |
| 06.jpg | fixed | 82.0 | [50, 150] | 0.57 | 6 |
| 07.jpg | median | 148.0 | [99, 196] | 2.05 | 47 |
| 07.jpg | noclose | 134.0 | [89, 178] | 4.42 | 171 |
| 07.jpg | fixed | 148.0 | [50, 150] | 2.51 | 46 |
| 08.jpg | median | 161.0 | [107, 214] | 1.9 | 46 |
| 08.jpg | noclose | 154.0 | [103, 204] | 4.48 | 177 |
| 08.jpg | fixed | 161.0 | [50, 150] | 2.47 | 53 |
| 09.jpg | median | 86.0 | [57, 114] | 1.63 | 29 |
| 09.jpg | noclose | 81.0 | [54, 107] | 5.29 | 189 |
| 09.jpg | fixed | 86.0 | [50, 150] | 1.43 | 23 |
| 10.jpg | median | 153.0 | [102, 203] | 4.46 | 112 |
| 10.jpg | noclose | 97.0 | [64, 129] | 7.99 | 273 |
| 10.jpg | fixed | 153.0 | [50, 150] | 4.96 | 102 |
| 11.jpg | median | 177.0 | [118, 235] | 0.79 | 10 |
| 11.jpg | noclose | 153.0 | [102, 203] | 4.08 | 165 |
| 11.jpg | fixed | 177.0 | [50, 150] | 1.75 | 30 |
| 12.jpg | median | 153.0 | [102, 203] | 2.82 | 53 |
| 12.jpg | noclose | 137.0 | [91, 182] | 6.23 | 221 |
| 12.jpg | fixed | 153.0 | [50, 150] | 3.46 | 61 |
| 13.jpg | median | 189.0 | [126, 251] | 1.68 | 35 |
| 13.jpg | noclose | 182.0 | [121, 242] | 5.04 | 188 |
| 13.jpg | fixed | 189.0 | [50, 150] | 3.65 | 64 |
| 14.jpg | median | 170.0 | [113, 226] | 1.11 | 23 |
| 14.jpg | noclose | 165.0 | [110, 219] | 4.59 | 171 |
| 14.jpg | fixed | 170.0 | [50, 150] | 1.73 | 36 |
| 15.jpg | median | 174.0 | [116, 231] | 1.55 | 25 |
| 15.jpg | noclose | 161.0 | [107, 214] | 4.58 | 176 |
| 15.jpg | fixed | 174.0 | [50, 150] | 2.18 | 37 |

## Eval: median

| Кадр | Лист | Contour IoU | Hough IoU | Hough успех/20 | Auto IoU / путь | мс C / H / A |
| --- | --- | --- | --- | --- | --- | --- |
| 01.jpg | True | 0.994 | 0.984 | 20 | 0.994 / contour | 16.2 / 23.9 / 14.8 |
| 02.jpg | True | 0.992 | 0.986 | 20 | 0.992 / contour | 14.8 / 22.7 / 12.7 |
| 03.jpg | True | 0.0 | 0.891 | 16 | 0.891 / hough | 10.0 / 23.9 / 25.7 |
| 04.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 10.9 / 15.6 / 15.8 |
| 05.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.8 / 18.6 / 19.6 |
| 06.jpg | True | 0.0 | 0.985 | 20 | 0.985 / hough | 12.4 / 21.1 / 22.2 |
| 07.jpg | True | 0.0 | 0.986 | 19 | 0.986 / hough | 11.9 / 23.1 / 24.1 |
| 08.jpg | True | 0.0 | 0.984 | 20 | 0.984 / hough | 11.7 / 24.2 / 25.2 |
| 09.jpg | True | 0.0 | 0.974 | 19 | 0.974 / hough | 12.0 / 23.0 / 23.1 |
| 10.jpg | True | 0.0 | 0.582 | 3 | 0.582 / hough | 12.8 / 29.2 / 28.9 |
| 11.jpg | True | 0.0 | 0.248 | 0 | 0.248 / hough | 10.8 / 18.7 / 18.9 |
| 12.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.5 / 22.3 / 24.0 |
| 13.jpg | True | 0.993 | 0.0 | 0 | 0.993 / contour | 12.4 / 20.1 / 13.6 |
| 14.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 10.5 / 19.0 / 20.8 |
| 15.jpg | True | 0.0 | 0.967 | 20 | 0.967 / hough | 11.2 / 21.0 / 24.0 |
| 16.jpg | False | False | False | 20 | False / None | 11.6 / 23.3 / 23.7 |
| 17.jpg | False | False | False | 20 | False / None | 9.8 / 17.6 / 17.7 |
| 18.jpg | False | False | False | 20 | False / None | 10.2 / 11.1 / 11.5 |

## Eval: fixed

| Кадр | Лист | Contour IoU | Hough IoU | Hough успех/20 | Auto IoU / путь | мс C / H / A |
| --- | --- | --- | --- | --- | --- | --- |
| 01.jpg | True | 0.874 | 0.986 | 16 | 0.874 / contour | 12.8 / 25.8 / 12.6 |
| 02.jpg | True | 0.992 | 0.0 | 1 | 0.992 / contour | 13.0 / 25.4 / 13.4 |
| 03.jpg | True | 0.0 | 0.987 | 12 | 0.987 / hough | 10.6 / 26.4 / 23.2 |
| 04.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.3 / 19.7 / 20.2 |
| 05.jpg | True | 0.992 | 0.563 | 10 | 0.992 / contour | 11.7 / 23.4 / 12.3 |
| 06.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.5 / 17.2 / 16.0 |
| 07.jpg | True | 0.0 | 0.986 | 19 | 0.986 / hough | 10.7 / 24.4 / 22.5 |
| 08.jpg | True | 0.0 | 0.985 | 20 | 0.985 / hough | 12.1 / 24.6 / 24.4 |
| 09.jpg | True | 0.0 | 0.541 | 0 | 0.541 / hough | 9.9 / 20.7 / 20.5 |
| 10.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.9 / 26.6 / 26.4 |
| 11.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 9.7 / 20.7 / 21.4 |
| 12.jpg | True | 0.98 | 0.0 | 0 | 0.98 / contour | 13.9 / 23.0 / 13.9 |
| 13.jpg | True | 0.993 | 0.0 | 1 | 0.993 / contour | 13.3 / 24.0 / 14.3 |
| 14.jpg | True | 0.986 | 0.986 | 20 | 0.986 / contour | 13.2 / 21.9 / 12.5 |
| 15.jpg | True | 0.0 | 0.588 | 0 | 0.588 / hough | 11.5 / 23.6 / 23.7 |
| 16.jpg | False | False | False | 20 | False / None | 11.6 / 23.3 / 23.2 |
| 17.jpg | False | False | True | 3 | True / hough | 12.5 / 21.4 / 21.5 |
| 18.jpg | False | False | False | 20 | False / None | 9.1 / 11.0 / 10.1 |

## Eval: noclose

| Кадр | Лист | Contour IoU | Hough IoU | Hough успех/20 | Auto IoU / путь | мс C / H / A |
| --- | --- | --- | --- | --- | --- | --- |
| 01.jpg | True | 0.995 | 0.0 | 0 | 0.995 / contour | 12.8 / 33.8 / 12.2 |
| 02.jpg | True | 0.994 | 0.0 | 0 | 0.994 / contour | 17.2 / 34.4 / 16.5 |
| 03.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.3 / 31.3 / 31.7 |
| 04.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 13.4 / 31.5 / 32.6 |
| 05.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.5 / 30.5 / 30.9 |
| 06.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 12.3 / 33.1 / 29.1 |
| 07.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.0 / 32.8 / 32.7 |
| 08.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 14.1 / 34.7 / 41.1 |
| 09.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 13.0 / 34.3 / 35.4 |
| 10.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 15.1 / 41.4 / 41.0 |
| 11.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 11.7 / 30.9 / 30.4 |
| 12.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 16.0 / 38.9 / 40.2 |
| 13.jpg | True | 0.993 | 0.0 | 0 | 0.993 / contour | 15.5 / 32.8 / 15.0 |
| 14.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 13.4 / 32.4 / 33.9 |
| 15.jpg | True | 0.0 | 0.0 | 0 | 0.0 / None | 13.4 / 30.6 / 33.3 |
| 16.jpg | False | False | False | 20 | False / None | 13.7 / 29.4 / 29.4 |
| 17.jpg | False | False | False | 20 | False / None | 11.5 / 31.9 / 34.2 |
| 18.jpg | False | False | False | 20 | False / None | 10.3 / 10.6 / 10.1 |

## Сводка

| Пороги | Метод | IoU ≥ 0.9 | Средний IoU | Негативные отклонены | Среднее мс |
| --- | --- | --- | --- | --- | --- |
| median | contour | 3/15 | 0.199 | 3/3 | 11.8 |
| median | hough | 7/15 | 0.572 | 3/3 | 21.0 |
| median | auto | 8/15 | 0.64 | 3/3 | 20.3 |
| fixed | contour | 5/15 | 0.388 | 3/3 | 11.7 |
| fixed | hough | 5/15 | 0.441 | 2/3 | 22.4 |
| fixed | auto | 8/15 | 0.66 | 2/3 | 18.5 |
| noclose | contour | 3/15 | 0.199 | 3/3 | 13.2 |
| noclose | hough | 0/15 | 0.0 | 3/3 | 32.0 |
| noclose | auto | 3/15 | 0.199 | 3/3 | 29.4 |

## Сканирование и тени

| Кадр | Метод | Размер W,H | Чернила % | Совпадение % |
| --- | --- | --- | --- | --- |
| 02.jpg | otsu | [1450, 2051] | 11.01 | нет эталона |
| 02.jpg | adaptive | [1450, 2051] | 10.01 | нет эталона |
| 02.jpg | flat | [1450, 2051] | 7.08 | нет эталона |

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
python docscan.py noise data/01.jpg
python docscan.py noise data/02.jpg
python docscan.py noise data/03.jpg
python docscan.py noise data/01.jpg --add-sigma 5
python docscan.py noise data/01.jpg --add-sigma 10
python docscan.py noise data/01.jpg --add-sigma 25
python docscan.py edges data/01.jpg -o 'out\personal\01_edges_median.png'
python docscan.py edges data/01.jpg --close 0 -o 'out\personal\01_edges_noclose.png'
python docscan.py edges data/01.jpg --canny 50,150 -o 'out\personal\01_edges_fixed.png'
python docscan.py edges data/02.jpg -o 'out\personal\02_edges_median.png'
python docscan.py edges data/02.jpg --close 0 -o 'out\personal\02_edges_noclose.png'
python docscan.py edges data/02.jpg --canny 50,150 -o 'out\personal\02_edges_fixed.png'
python docscan.py edges data/03.jpg -o 'out\personal\03_edges_median.png'
python docscan.py edges data/03.jpg --close 0 -o 'out\personal\03_edges_noclose.png'
python docscan.py edges data/03.jpg --canny 50,150 -o 'out\personal\03_edges_fixed.png'
python docscan.py edges data/04.jpg -o 'out\personal\04_edges_median.png'
python docscan.py edges data/04.jpg --close 0 -o 'out\personal\04_edges_noclose.png'
python docscan.py edges data/04.jpg --canny 50,150 -o 'out\personal\04_edges_fixed.png'
python docscan.py edges data/05.jpg -o 'out\personal\05_edges_median.png'
python docscan.py edges data/05.jpg --close 0 -o 'out\personal\05_edges_noclose.png'
python docscan.py edges data/05.jpg --canny 50,150 -o 'out\personal\05_edges_fixed.png'
python docscan.py edges data/06.jpg -o 'out\personal\06_edges_median.png'
python docscan.py edges data/06.jpg --close 0 -o 'out\personal\06_edges_noclose.png'
python docscan.py edges data/06.jpg --canny 50,150 -o 'out\personal\06_edges_fixed.png'
python docscan.py edges data/07.jpg -o 'out\personal\07_edges_median.png'
python docscan.py edges data/07.jpg --close 0 -o 'out\personal\07_edges_noclose.png'
python docscan.py edges data/07.jpg --canny 50,150 -o 'out\personal\07_edges_fixed.png'
python docscan.py edges data/08.jpg -o 'out\personal\08_edges_median.png'
python docscan.py edges data/08.jpg --close 0 -o 'out\personal\08_edges_noclose.png'
python docscan.py edges data/08.jpg --canny 50,150 -o 'out\personal\08_edges_fixed.png'
python docscan.py edges data/09.jpg -o 'out\personal\09_edges_median.png'
python docscan.py edges data/09.jpg --close 0 -o 'out\personal\09_edges_noclose.png'
python docscan.py edges data/09.jpg --canny 50,150 -o 'out\personal\09_edges_fixed.png'
python docscan.py edges data/10.jpg -o 'out\personal\10_edges_median.png'
python docscan.py edges data/10.jpg --close 0 -o 'out\personal\10_edges_noclose.png'
python docscan.py edges data/10.jpg --canny 50,150 -o 'out\personal\10_edges_fixed.png'
python docscan.py edges data/11.jpg -o 'out\personal\11_edges_median.png'
python docscan.py edges data/11.jpg --close 0 -o 'out\personal\11_edges_noclose.png'
python docscan.py edges data/11.jpg --canny 50,150 -o 'out\personal\11_edges_fixed.png'
python docscan.py edges data/12.jpg -o 'out\personal\12_edges_median.png'
python docscan.py edges data/12.jpg --close 0 -o 'out\personal\12_edges_noclose.png'
python docscan.py edges data/12.jpg --canny 50,150 -o 'out\personal\12_edges_fixed.png'
python docscan.py edges data/13.jpg -o 'out\personal\13_edges_median.png'
python docscan.py edges data/13.jpg --close 0 -o 'out\personal\13_edges_noclose.png'
python docscan.py edges data/13.jpg --canny 50,150 -o 'out\personal\13_edges_fixed.png'
python docscan.py edges data/14.jpg -o 'out\personal\14_edges_median.png'
python docscan.py edges data/14.jpg --close 0 -o 'out\personal\14_edges_noclose.png'
python docscan.py edges data/14.jpg --canny 50,150 -o 'out\personal\14_edges_fixed.png'
python docscan.py edges data/15.jpg -o 'out\personal\15_edges_median.png'
python docscan.py edges data/15.jpg --close 0 -o 'out\personal\15_edges_noclose.png'
python docscan.py edges data/15.jpg --canny 50,150 -o 'out\personal\15_edges_fixed.png'
python docscan.py eval data --ann data/corners.json --seeds 20 --csv 'out\personal\eval_median.csv' --overlays 'out\personal\eval_median'
python docscan.py eval data --ann data/corners.json --seeds 20 --canny 50,150 --csv 'out\personal\eval_fixed.csv' --overlays 'out\personal\eval_fixed'
python docscan.py eval data --ann data/corners.json --seeds 20 --close 0 --csv 'out\personal\eval_noclose.csv' --overlays 'out\personal\eval_noclose'
python docscan.py scan data/02.jpg --canny 50,150 --binarize otsu -o 'out\personal\02_scan.jpg' --bw 'out\personal\02_bw_otsu.png'
python docscan.py scan data/02.jpg --canny 50,150 --binarize adaptive -o 'out\personal\02_scan.jpg' --bw 'out\personal\02_bw_adaptive.png'
python docscan.py scan data/02.jpg --canny 50,150 --binarize flat -o 'out\personal\02_scan.jpg' --bw 'out\personal\02_bw_flat.png'
```
