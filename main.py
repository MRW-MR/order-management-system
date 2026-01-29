"""
Главная точка входа в приложение
Автор: Владимир Новиков
Дата: 2024-01-26
"""
import sys
import os

# Добавляем папку src в path для импорта модулей
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from cli import main

if __name__ == "__main__":
    main()