"""Тест загрузчика учебников."""

from modules.textbook_loader import list_available_topics, load_topic

print("=" * 60)
print("📚 Тест загрузчика учебников")
print("=" * 60)

# Список всех тем
topics = list_available_topics()
print(f"\n📋 Найдено тем: {len(topics)}")
for t in topics:
    print(f"  - {t['title']} ({t['level']}) | {t['exercises_count']} упражнений")

# Загрузка конкретной темы
print("\n🔍 Загрузка темы 'Present Simple'...")
topic = load_topic("golitsynsky_beginner", "present_simple_basic")

if topic:
    print("✅ Тема успешно загружена!")
    print(f"   Название: {topic['metadata']['title']}")
    print(f"   Правил: {len(topic['grammar_rules'])}")
    print(f"   Слов: {len(topic['vocabulary'])}")
    print(f"   Упражнений: {len(topic['exercises'])}")
else:
    print("❌ Тема не найдена")
