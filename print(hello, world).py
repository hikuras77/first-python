#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import os
from datetime import datetime
from collections import defaultdict

DATA_FILE = "purchases.json"

def load_data(filepath):
    """
    Загружает список покупок из JSON-файла.
    Возвращает только корректные записи, игнорируя повреждённые.
    """
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)
                if not isinstance(raw_data, list):
                    print("Файл данных имеет неверный формат. Будет создан новый.")
                    return []
                # Фильтрация корректных записей
                valid_data = [rec for rec in raw_data if is_valid_purchase(rec)]
                if len(valid_data) < len(raw_data):
                    print(f"Внимание: {len(raw_data) - len(valid_data)} записей повреждены и были пропущены.")
                return valid_data
        except (json.JSONDecodeError, IOError) as e:
            print(f"Ошибка чтения файла: {e}. Будет создан новый.")
            return []
    return []

def is_valid_purchase(record):
    """Проверяет, содержит ли запись все обязательные поля с корректными типами."""
    if not isinstance(record, dict):
        return False
    required = {'name', 'category', 'date', 'cost'}
    if not required.issubset(record.keys()):
        return False
    # Дополнительно можно проверить типы, но здесь достаточно наличия
    return True

def save_data(filepath, data):
    """
    Сохраняет список покупок в JSON-файл.
    Возвращает True при успехе, False при ошибке.
    """
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except IOError as e:
        print(f"Ошибка сохранения данных: {e}")
        return False

def validate_date(date_str):
    """Проверяет, соответствует ли строка дате YYYY-MM-DD."""
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def validate_cost(cost_str):
    """Проверяет, является ли строка положительным числом."""
    try:
        cost = float(cost_str)
        if cost <= 0:
            return False
        return True
    except ValueError:
        return False

def add_purchase(data):
    """Добавляет новую покупку в список и сохраняет данные."""
    print("\n--- Добавление новой покупки ---")
    name = input("Название товара: ").strip()
    while not name:
        name = input("Название не может быть пустым. Введите ещё раз: ").strip()
    
    category = input("Категория: ").strip()
    while not category:
        category = input("Категория не может быть пустой. Введите ещё раз: ").strip()
    
    date = input("Дата покупки (ГГГГ-ММ-ДД): ").strip()
    while not validate_date(date):
        date = input("Неверный формат даты. Используйте ГГГГ-ММ-ДД: ").strip()
    
    cost = input("Стоимость: ").strip()
    while not validate_cost(cost):
        cost = input("Стоимость должна быть положительным числом. Введите ещё раз: ").strip()
    cost = float(cost)
    
    purchase = {
        "name": name,
        "category": category,
        "date": date,
        "cost": cost
    }
    data.append(purchase)
    if save_data(DATA_FILE, data):
        print("Покупка успешно добавлена и сохранена!")
    else:
        print("Покупка добавлена в память, но не сохранена на диск. При следующем успешном сохранении изменения будут записаны.")

def display_purchases(purchases):
    """Выводит форматированный список покупок."""
    if not purchases:
        print("Нет записей для отображения.")
        return
    print(f"\n{'Название':<20} {'Категория':<15} {'Дата':<12} {'Стоимость':>10}")
    print("-" * 60)
    total = 0.0
    for p in purchases:
        print(f"{p['name']:<20} {p['category']:<15} {p['date']:<12} {p['cost']:>10.2f}")
        total += p['cost']
    print("-" * 60)
    print(f"Всего позиций: {len(purchases)}, общая сумма: {total:.2f}")

def view_history(data):
    """Подменю просмотра истории с фильтрацией."""
    while True:
        print("\n--- Просмотр истории ---")
        print("1. Все покупки")
        print("2. По дате")
        print("3. По категории")
        print("4. Назад")
        choice = input("Выберите действие (1-4): ").strip()
        
        if choice == "1":
            display_purchases(data)
        elif choice == "2":
            date_filter = input("Введите дату (ГГГГ-ММ-ДД): ").strip()
            if not validate_date(date_filter):
                print("Неверный формат даты.")
                continue
            filtered = [p for p in data if p['date'] == date_filter]
            display_purchases(filtered)
        elif choice == "3":
            cat_filter = input("Введите категорию: ").strip()
            if not cat_filter:
                print("Категория не может быть пустой.")
                continue
            filtered = [p for p in data if p['category'].lower() == cat_filter.lower()]
            display_purchases(filtered)
        elif choice == "4":
            break
        else:
            print("Неверный ввод. Пожалуйста, выберите от 1 до 4.")

def show_statistics(data):
    """Выводит комплексную аналитику по покупкам."""
    if not data:
        print("\n--- Статистика ---")
        print("Нет данных для анализа.")
        return

    print("\n========== АНАЛИТИКА ПОКУПОК ==========")

    # 1. Общая сумма расходов
    total_spent = sum(p['cost'] for p in data)
    print(f"\n1. Общая сумма расходов: {total_spent:.2f}")

    # 2. Топ самых покупаемых товаров (по количеству покупок)
    item_counts = defaultdict(int)
    for p in data:
        item_counts[p['name']] += 1
    # Сортировка по убыванию количества, затем по имени (для детерминизма)
    top_items = sorted(item_counts.items(), key=lambda x: (-x[1], x[0]))
    print("\n2. Топ самых покупаемых товаров (по количеству):")
    if top_items:
        for i, (item, count) in enumerate(top_items, 1):
            print(f"   {i}. {item} – {count} раз(а)")
            if i >= 5:  # показываем не более 5
                break
    else:
        print("   Нет данных")

    # 3. Распределение трат по категориям
    cat_spending = defaultdict(float)
    for p in data:
        cat_spending[p['category']] += p['cost']
    print("\n3. Распределение трат по категориям:")
    if cat_spending:
        for cat, total in sorted(cat_spending.items(), key=lambda x: x[1], reverse=True):
            print(f"   {cat}: {total:.2f}")
    else:
        print("   Нет данных")

    # 4. Динамика расходов по дням
    daily_spending = defaultdict(float)
    for p in data:
        daily_spending[p['date']] += p['cost']
    sorted_days = sorted(daily_spending.items(), key=lambda x: x[0])
    print("\n4. Динамика расходов по дням:")
    if sorted_days:
        for day, total in sorted_days:
            print(f"   {day}: {total:.2f}")
    else:
        print("   Нет данных")
    print("=" * 40)

def main():
    """Главное меню приложения."""
    purchases = load_data(DATA_FILE)
    print("=== ЛИЧНЫЙ МЕНЕДЖЕР ПОКУПОК ===")
    
    while True:
        print("\nГЛАВНОЕ МЕНЮ:")
        print("1. Добавить покупку")
        print("2. Просмотр истории")
        print("3. Аналитика")
        print("4. Выход")
        choice = input("Ваш выбор (1-4): ").strip()
        
        if choice == "1":
            add_purchase(purchases)
        elif choice == "2":
            view_history(purchases)
        elif choice == "3":
            show_statistics(purchases)
        elif choice == "4":
            # При выходе пытаемся сохранить, если есть несохранённые изменения
            if save_data(DATA_FILE, purchases):
                print("Данные успешно сохранены. До свидания!")
            else:
                print("Не удалось сохранить данные. Попробуйте устранить проблему и повторите сохранение позже.")
            break
        else:
            print("Неверный выбор. Пожалуйста, введите число от 1 до 4.")

if __name__ == "__main__":
    main()