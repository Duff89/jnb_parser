## JNB parser - парсер сайта joesnewbalanceoutlet.com

Асинхронный парсер товаров с поддержкой прокси, ретраев и обработки товарных вариаций (стиль / ширина / размер)

### Возможности
- Асинхронный HTTP-клиент (curl_cffi)
- Поддержка прокси (опционально)
- Retry-механизм с задержками

### Парсинг:
- styles (цвет/стиль)
- wides (ширина)
- sizes (размеры)
- Генерация всех доступных комбинаций товаров
- Сохранение результата в CSV
- Разделение логики (parser / client / utils)

### Установка

Установить зависимости (Poetry)
```bash
poetry install
```
Активировать окружение
```bash
poetry shell
```

### Запуск
Вариант 1 — локально
```bash
python main.py
```
Вариант 2 — с Docker

Собрать
```bash
docker build -t product-parser .
```
Запустить со своими параметрами
```bash
docker run --rm \
  -v $(pwd)/urls.txt:/app/urls.txt \
  -v $(pwd)/proxies.txt:/app/proxies.txt \
  -v $(pwd)/results:/app/results \
  product-parser
```

Или запустить на дефолтных настройках
```bash
docker run --rm product-parser
```
### Входные данные
urls.txt
```bash
https://www.joesnewbalanceoutlet.com/pd/fresh-foam-x-1080v14/M1080V14-47512-PMG-NA.html?dwvar_M1080V14-47512-PMG-NA_style=M1080G14
https://www.joesnewbalanceoutlet.com/pd/fuelcell-supercomp-trail/MTTRXV1-52350.html?dwvar_MTTRXV1-52350_style=MTTRXUR1
https://www.joesnewbalanceoutlet.com/pd/fresh-foam-x-hierro-v9/MTHIERV9-50176.html?dwvar_MTHIERV9-50176_style=MTHIERO9
```

proxies.txt (опционально)
```Markdown
http://user:pass@ip:port
http://user:pass@ip:port
```

### Выходные данные
Результат сохраняется в:
```Markdown
results/result_YYYY-MM-DD_HH-MM-SS.csv
```

### Технологии

- Python 3.12
- asyncio
- curl_cffi
- selectolax
- loguru
- Poetry
- Docker

### Логика парсинга:
1) Получение начальных страниц (quickview)
2) Извлечение доступных styles
3) Перебор styles → получение wides
4) Перебор wides → получение sizes
5) Генерация финальных комбинаций
6) Flatten → CSV

### Обход защиты:
- Используется curl_cffi для выполнения HTTP-запросов с имитацией браузера
- Данные получаются через быстрые страницы (quickview)
- Также исследован альтернативный endpoint рекомендаций (CQRecomm-Start), позволяющий получать данные (цены) сразу по группе товаров