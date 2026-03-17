#!/bin/bash

echo "Генерируем нагрузку для Grafana..."

# Бесконечный цикл с разными типами запросов
while true; do
  # Корневые запросы (быстрые)
  for i in {1..10}; do
    curl -s http://localhost:8000/ > /dev/null &
  done

  # Создаем items (медленнее, с записью в БД)
  for i in {1..3}; do
    curl -s -X POST "http://localhost:8000/items/?name=test$i&description=load$i" > /dev/null &
  done

  # Читаем items
  for i in {1..5}; do
    curl -s http://localhost:8000/items/$((RANDOM % 5 + 1)) > /dev/null 2>&1 &
  done

  # Ждем немного для распределения нагрузки
  sleep 2

  # Иногда делаем паузу, чтобы увидеть спады
  if [ $((RANDOM % 10)) -eq 0 ]; then
    echo "Пауза 5 секунд..."
    sleep 5
  fi
done