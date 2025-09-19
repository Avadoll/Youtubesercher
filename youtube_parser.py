#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube Video Parser
Парсер для поиска видео на YouTube у конкретного пользователя по ключевому слову
"""

import os
import re
import json
import time
from typing import List, Dict, Optional
from urllib.parse import urlencode, urlparse, parse_qs
import requests
from bs4 import BeautifulSoup
import yt_dlp
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()


class YouTubeParser:
    """Класс для парсинга видео YouTube"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Инициализация парсера
        
        Args:
            api_key: API ключ YouTube Data API v3 (опционально)
        """
        self.api_key = api_key or os.getenv('YOUTUBE_API_KEY')
        self.base_url = "https://www.googleapis.com/youtube/v3"
        self.session = requests.Session()
        
        # Настройки для yt-dlp
        self.ytdl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': True,
        }
    
    def search_channel_videos_api(self, channel_name: str, keyword: str, max_results: int = 50) -> List[Dict]:
        """
        Поиск видео на канале через YouTube API
        
        Args:
            channel_name: Имя канала или ID канала
            keyword: Ключевое слово для поиска
            max_results: Максимальное количество результатов
            
        Returns:
            Список словарей с информацией о видео
        """
        if not self.api_key:
            raise ValueError("YouTube API key не найден. Установите YOUTUBE_API_KEY в .env файле")
        
        # Получаем ID канала
        channel_id = self._get_channel_id(channel_name)
        if not channel_id:
            return []
        
        videos = []
        next_page_token = None
        
        while len(videos) < max_results:
            # Параметры для поиска видео на канале
            params = {
                'part': 'snippet',
                'channelId': channel_id,
                'q': keyword,
                'type': 'video',
                'order': 'relevance',
                'maxResults': min(50, max_results - len(videos)),
                'key': self.api_key
            }
            
            if next_page_token:
                params['pageToken'] = next_page_token
            
            try:
                response = self.session.get(f"{self.base_url}/search", params=params)
                response.raise_for_status()
                data = response.json()
                
                for item in data.get('items', []):
                    video_info = {
                        'video_id': item['id']['videoId'],
                        'title': item['snippet']['title'],
                        'description': item['snippet']['description'],
                        'published_at': item['snippet']['publishedAt'],
                        'channel_title': item['snippet']['channelTitle'],
                        'url': f"https://www.youtube.com/watch?v={item['id']['videoId']}",
                        'thumbnail': item['snippet']['thumbnails'].get('medium', {}).get('url', '')
                    }
                    videos.append(video_info)
                
                next_page_token = data.get('nextPageToken')
                if not next_page_token:
                    break
                    
            except requests.RequestException as e:
                print(f"Ошибка при запросе к API: {e}")
                break
        
        return videos
    
    def search_channel_videos_scraping(self, channel_name: str, keyword: str, max_results: int = 50) -> List[Dict]:
        """
        Поиск видео на канале через веб-скрапинг (без API)
        
        Args:
            channel_name: Имя канала или URL канала
            keyword: Ключевое слово для поиска
            max_results: Максимальное количество результатов
            
        Returns:
            Список словарей с информацией о видео
        """
        try:
            # Формируем URL канала
            if channel_name.startswith('http'):
                channel_url = channel_name
            elif channel_name.startswith('@'):
                channel_url = f"https://www.youtube.com/{channel_name}/videos"
            elif channel_name.startswith('UC'):
                channel_url = f"https://www.youtube.com/channel/{channel_name}/videos"
            else:
                channel_url = f"https://www.youtube.com/c/{channel_name}/videos"
            
            # Используем yt-dlp для получения списка видео
            with yt_dlp.YoutubeDL(self.ytdl_opts) as ydl:
                try:
                    channel_info = ydl.extract_info(channel_url, download=False)
                    all_videos = channel_info.get('entries', [])
                except Exception as e:
                    print(f"Ошибка при извлечении информации о канале: {e}")
                    return []
            
            # Фильтруем видео по ключевому слову
            filtered_videos = []
            keyword_lower = keyword.lower()
            
            for video in all_videos:
                if not video:
                    continue
                    
                title = video.get('title', '').lower()
                description = video.get('description', '').lower()
                
                if keyword_lower in title or keyword_lower in description:
                    video_info = {
                        'video_id': video.get('id', ''),
                        'title': video.get('title', ''),
                        'description': video.get('description', ''),
                        'published_at': video.get('upload_date', ''),
                        'channel_title': video.get('uploader', ''),
                        'url': video.get('webpage_url', ''),
                        'thumbnail': video.get('thumbnail', ''),
                        'duration': video.get('duration', 0),
                        'view_count': video.get('view_count', 0)
                    }
                    filtered_videos.append(video_info)
                    
                    if len(filtered_videos) >= max_results:
                        break
            
            return filtered_videos
            
        except Exception as e:
            print(f"Ошибка при скрапинге: {e}")
            return []
    
    def _get_channel_id(self, channel_name: str) -> Optional[str]:
        """
        Получение ID канала по имени
        
        Args:
            channel_name: Имя канала
            
        Returns:
            ID канала или None
        """
        if channel_name.startswith('UC') and len(channel_name) == 24:
            return channel_name
        
        params = {
            'part': 'id',
            'forUsername': channel_name,
            'key': self.api_key
        }
        
        try:
            response = self.session.get(f"{self.base_url}/channels", params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get('items'):
                return data['items'][0]['id']
            
            # Если не найден по username, пробуем поиск
            params = {
                'part': 'id',
                'q': channel_name,
                'type': 'channel',
                'maxResults': 1,
                'key': self.api_key
            }
            
            response = self.session.get(f"{self.base_url}/search", params=params)
            response.raise_for_status()
            data = response.json()
            
            if data.get('items'):
                return data['items'][0]['id']['channelId']
                
        except requests.RequestException as e:
            print(f"Ошибка при получении ID канала: {e}")
        
        return None
    
    def save_results(self, videos: List[Dict], filename: str = "youtube_results.json"):
        """
        Сохранение результатов в JSON файл
        
        Args:
            videos: Список видео
            filename: Имя файла для сохранения
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(videos, f, ensure_ascii=False, indent=2)
            print(f"Результаты сохранены в файл: {filename}")
        except Exception as e:
            print(f"Ошибка при сохранении файла: {e}")
    
    def print_results(self, videos: List[Dict]):
        """
        Вывод результатов в консоль
        
        Args:
            videos: Список видео
        """
        if not videos:
            print("Видео не найдены")
            return
        
        print(f"\nНайдено видео: {len(videos)}")
        print("-" * 80)
        
        for i, video in enumerate(videos, 1):
            print(f"{i}. {video['title']}")
            print(f"   URL: {video['url']}")
            print(f"   Канал: {video['channel_title']}")
            if video.get('published_at'):
                print(f"   Дата: {video['published_at']}")
            if video.get('view_count'):
                print(f"   Просмотры: {video['view_count']:,}")
            print()


def main():
    """Основная функция для запуска парсера"""
    parser = YouTubeParser()
    
    # Получаем параметры от пользователя
    channel_name = input("Введите имя канала (или @username, или URL): ").strip()
    keyword = input("Введите ключевое слово для поиска: ").strip()
    max_results = input("Максимальное количество результатов (по умолчанию 20): ").strip()
    
    if not max_results:
        max_results = 20
    else:
        try:
            max_results = int(max_results)
        except ValueError:
            max_results = 20
    
    print(f"\nПоиск видео на канале '{channel_name}' по ключевому слову '{keyword}'...")
    
    # Пробуем сначала API, потом скрапинг
    videos = []
    
    if parser.api_key:
        print("Используем YouTube API...")
        try:
            videos = parser.search_channel_videos_api(channel_name, keyword, max_results)
        except Exception as e:
            print(f"Ошибка API: {e}")
    
    if not videos:
        print("Используем веб-скрапинг...")
        videos = parser.search_channel_videos_scraping(channel_name, keyword, max_results)
    
    # Выводим результаты
    parser.print_results(videos)
    
    # Предлагаем сохранить результаты
    if videos:
        save = input("\nСохранить результаты в JSON файл? (y/n): ").strip().lower()
        if save in ('y', 'yes', 'да', 'д'):
            filename = input("Имя файла (по умолчанию youtube_results.json): ").strip()
            if not filename:
                filename = "youtube_results.json"
            parser.save_results(videos, filename)


if __name__ == "__main__":
    main()
