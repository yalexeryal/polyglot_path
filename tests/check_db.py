"""Скрипт для проверки сохраненных результатов диагностики и плана."""

import json

from database.database import get_db
from database.models import DiagnosticResult, StudyPlan, User

db = get_db()

# Берем первого попавшегося пользователя для проверки (или укажите свой email)
user = db.query(User).first()
if not user:
    print("❌ Пользователи не найдены в базе данных.")
    exit()

print(f"👤 Пользователь: {user.display_name} (ID: {user.id})")
print(f"📊 Текущий уровень в профиле: {user.current_level}")
print("-" * 60)

# Проверяем результаты диагностики
diag = db.query(DiagnosticResult).filter(DiagnosticResult.user_id == user.id).first()
if diag:
    print("✅ Результаты диагностики найдены:")
    print(f"   - Уровень: {diag.detected_level}")
    print(f"   - Баллы: {diag.total_score}/31")
    print(f"   - Слабые места: {diag.weak_spots_json}")
else:
    print("❌ Результаты диагностики НЕ найдены.")

print("-" * 60)

# Проверяем план обучения
plan = db.query(StudyPlan).filter(StudyPlan.user_id == user.id).first()
if plan and plan.plan_json:
    print("✅ План обучения найден в базе данных!")
    try:
        plan_data = json.loads(plan.plan_json)
        print(f"   - Название плана: {plan_data.get('title', 'Без названия')}")
        print(f"   - Количество недель: {len(plan_data.get('weeks', []))}")
    except json.JSONDecodeError:
        print("   ⚠️ ОШИБКА: Данные в plan_json не являются валидным JSON!")
        print(f"   Сырые данные: {plan.plan_json[:200]}...")
else:
    print("❌ План обучения НЕ найден в базе данных (plan_json пуст или записи нет).")
