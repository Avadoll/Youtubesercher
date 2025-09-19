#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Пример использования YouTube парсера
"""

from youtube_parser import YouTubeParser


def example_usage():
    """Пример использования парсера"""
    
    # Создаём экземпляр парсера
    parser = YouTubeParser()
    
    print("=== Пример работы YouTube парсера ===\n")
    
    # Пример 1: Поиск по handle (@username)
    print("1. Поиск видео по @username...")
    videos = parser.search_channel_videos_scraping("@mkbhd", "review", max_results=5)
    
    if videos:
        print(f"Найдено {len(videos)} видео:")
        for i, video in enumerate(videos[:3], 1):
            print(f"   {i}. {video['title']}")
            print(f"      URL: {video['url']}")
    else:
        print("   Видео не найдены или канал не найден")
    
    print("\n" + "-"*50 + "\n")
    
    # Пример 2: Поиск по ID канала
    print("2. Поиск видео по channel ID...")
    # Пример с популярным каналом
    videos = parser.search_channel_videos_scraping("UC-lHJZR3Gqxm24_Vd_AJ5Yw", "tutorial", max_results=3)
    
    if videos:
        print(f"Найдено {len(videos)} видео:")
        for i, video in enumerate(videos, 1):
            print(f"   {i}. {video['title']}")
    else:
        print("   Видео не найдены")
    
    print("\n" + "-"*50 + "\n")
    
    # Пример 3: Поиск с сохранением результатов
    print("3. Поиск с сохранением результатов...")
    videos = parser.search_channel_videos_scraping("@veritasium", "physics", max_results=5)
    
    if videos:
        parser.save_results(videos, "example_results.json")
        print(f"Найдено и сохранено {len(videos)} видео в example_results.json")
    else:
        print("   Видео не найдены")


if __name__ == "__main__":
    example_usage()
