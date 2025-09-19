#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Простой запуск YouTube парсера
"""

import sys
import os
from youtube_parser import YouTubeParser


def quick_search():
    """Быстрый поиск с предустановленными параметрами"""
    
    # Популярные каналы для тестирования
    test_channels = {
        '1': '@mkbhd',
        '2': '@veritasium', 
        '3': '@3blue1brown',
        '4': '@kurzgesagt',
        '5': 'custom'
    }
    
    print("YouTube Video Parser - Быстрый запуск")
    print("="*40)
    print("\nВыберите канал для поиска:")
    print("1. @mkbhd (технологии)")
    print("2. @veritasium (наука)")
    print("3. @3blue1brown (математика)")
    print("4. @kurzgesagt (анимация, наука)")
    print("5. Ввести свой канал")
    
    choice = input("\nВаш выбор (1-5): ").strip()
    
    if choice in test_channels:
        if choice == '5':
            channel = input("Введите имя канала: ").strip()
        else:
            channel = test_channels[choice]
    else:
        print("Неверный выбор, используем @mkbhd")
        channel = '@mkbhd'
    
    keyword = input("Введите ключевое слово для поиска: ").strip()
    if not keyword:
        keyword = "review"
        print(f"Используем ключевое слово по умолчанию: {keyword}")
    
    max_results = input("Количество результатов (по умолчанию 10): ").strip()
    if not max_results:
        max_results = 10
    else:
        try:
            max_results = int(max_results)
        except ValueError:
            max_results = 10
    
    print(f"\nПоиск видео на канале '{channel}' по слову '{keyword}'...")
    print("Это может занять некоторое время...\n")
    
    parser = YouTubeParser()
    videos = parser.search_channel_videos_scraping(channel, keyword, max_results)
    
    if videos:
        parser.print_results(videos)
        
        save = input("Сохранить результаты? (y/n): ").strip().lower()
        if save in ('y', 'yes', 'да', 'д'):
            filename = f"search_{channel.replace('@', '').replace('/', '_')}_{keyword}.json"
            parser.save_results(videos, filename)
    else:
        print("Видео не найдены. Возможные причины:")
        print("- Канал не существует или недоступен")
        print("- Ключевое слово не найдено в названиях/описаниях видео")
        print("- Проблемы с подключением к интернету")


if __name__ == "__main__":
    try:
        quick_search()
    except KeyboardInterrupt:
        print("\n\nПрограмма прервана пользователем")
    except Exception as e:
        print(f"\nОшибка: {e}")
        print("Попробуйте запустить youtube_parser.py для полного функционала")
