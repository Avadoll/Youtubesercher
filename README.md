# YouTube Video Parser

Парсер для поиска видео на YouTube у конкретного пользователя по ключевому слову.

## Возможности

- Поиск видео по ключевому слову на конкретном канале YouTube
- Работа через YouTube Data API v3 (рекомендуется) или веб-скрапинг
- Поддержка различных форматов имён каналов (@username, channel ID, custom URL)
- Сохранение результатов в JSON формате
- Подробная информация о каждом найденном видео

## Установка

1. Установите Python 3.7+
2. Установите зависимости:
```bash
pip install -r requirements.txt
```

3. (Опционально) Получите YouTube API ключ:
   - Перейдите в [Google Cloud Console](https://console.developers.google.com/)
   - Создайте новый проект или выберите существующий
   - Включите YouTube Data API v3
   - Создайте API ключ
   - Скопируйте `env_example.txt` в `.env` и добавьте ваш API ключ

## Использование

### Интерактивный режим

Запустите скрипт:
```bash
python youtube_parser.py
```

Введите:
- Имя канала (поддерживаются форматы: `@username`, `channelname`, `UC...`, или полный URL)
- Ключевое слово для поиска
- Максимальное количество результатов

### Программное использование

```python
from youtube_parser import YouTubeParser

# Создаём экземпляр парсера
parser = YouTubeParser(api_key='your_api_key')  # API ключ опционален

# Поиск через API (если есть ключ)
videos = parser.search_channel_videos_api('@channelname', 'keyword', max_results=20)

# Или поиск через веб-скрапинг (без API ключа)
videos = parser.search_channel_videos_scraping('@channelname', 'keyword', max_results=20)

# Вывод результатов
parser.print_results(videos)

# Сохранение в JSON
parser.save_results(videos, 'results.json')
```

## Форматы имён каналов

Парсер поддерживает различные форматы:

- `@username` - новый формат YouTube handles
- `channelname` - пользовательское имя канала
- `UCxxxxxxxxxxxxxxxxxxxxxxxxx` - ID канала (24 символа, начинается с UC)
- `https://www.youtube.com/channel/UCxxxxx` - полный URL канала
- `https://www.youtube.com/c/channelname` - URL с пользовательским именем
- `https://www.youtube.com/@username` - URL с handle

## Структура результатов

Каждое найденное видео содержит:

```json
{
  "video_id": "dQw4w9WgXcQ",
  "title": "Название видео",
  "description": "Описание видео",
  "published_at": "2021-01-01T00:00:00Z",
  "channel_title": "Название канала",
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "thumbnail": "https://i.ytimg.com/vi/dQw4w9WgXcQ/mqdefault.jpg",
  "duration": 212,
  "view_count": 1000000
}
```

## Ограничения

### YouTube API
- Требует API ключ
- Лимит 10,000 запросов в день (бесплатный тариф)
- Более быстрый и надёжный

### Веб-скрапинг
- Не требует API ключ
- Может быть медленнее
- Может прекратить работу при изменениях на сайте YouTube
- Использует yt-dlp для извлечения данных

## Устранение неполадок

1. **Ошибка "API key не найден"**
   - Убедитесь, что API ключ правильно указан в `.env` файле
   - Или используйте веб-скрапинг режим

2. **Канал не найден**
   - Проверьте правильность написания имени канала
   - Попробуйте разные форматы (@username, channel ID, etc.)

3. **Медленная работа**
   - Уменьшите количество результатов
   - Используйте API вместо веб-скрапинга

## Зависимости

- `yt-dlp` - для веб-скрапинга YouTube
- `requests` - для HTTP запросов к API
- `beautifulsoup4` - для парсинга HTML (резерв)
- `google-api-python-client` - для работы с YouTube API
- `python-dotenv` - для загрузки переменных окружения

## Лицензия

MIT License
