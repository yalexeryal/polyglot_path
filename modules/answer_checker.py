"""
Модуль для локальной проверки ответов ученика перед отправкой в ИИ.
"""
import re


class AnswerChecker:
    """Класс для многоуровневой проверки ответов."""

    @staticmethod
    def _normalize(text: str) -> str:
        """Убирает лишние пробелы и пробелы перед знаками препинания."""
        text = text.strip()
        # Заменяем пробелы перед ? . ! на отсутствие пробела (например, "word ?" -> "word?")
        text = re.sub(r'\s+([?.!])', r'\1', text)
        return text

    @staticmethod
    def _strip_punctuation(text: str) -> str:
        """Удаляет все знаки препинания в конце строки для сравнения основы."""
        return re.sub(r'[?.!]+$', '', text).strip().lower()

    def check(self, user_answer: str, correct_answers_str: str) -> dict:
        """
        Проверяет ответ ученика.

        Returns:
            dict: {
                "is_correct": bool,
                "feedback": str,
                "needs_ai": bool,
                "user_answer": str (только если needs_ai=True),
                "correct_answer": str (только если needs_ai=True)
            }
        """
        if not user_answer or not user_answer.strip():
            return {
                "is_correct": False,
                "feedback": "Вы не ввели ответ.",
                "needs_ai": False
            }

        correct_answers = [ans.strip() for ans in correct_answers_str.split(" / ")]
        user_norm = self._normalize(user_answer)

        # Уровень 1: Точное совпадение (с учетом регистра и пунктуации)
        for correct_ans in correct_answers:
            correct_norm = self._normalize(correct_ans)
            if user_norm == correct_norm:
                return {
                    "is_correct": True,
                    "feedback": "✅ Отлично! Всё верно.",
                    "needs_ai": False
                }

        # Уровень 2: Совпадение с точностью до регистра (например, "do you" вместо "Do you")
        for correct_ans in correct_answers:
            correct_norm = self._normalize(correct_ans)
            if user_norm.lower() == correct_norm.lower():
                return {
                    "is_correct": True,  # Считаем верным по смыслу, но с замечанием
                    "feedback": "⚠️ Верно по смыслу, но обратите внимание на заглавные буквы. Предложение должно начинаться с большой буквы.",
                    "needs_ai": False
                }

        # Уровень 3: Совпадение с точностью до пунктуации (основа слов совпадает)
        user_base = self._strip_punctuation(user_norm)
        for correct_ans in correct_answers:
            correct_norm = self._normalize(correct_ans)
            correct_base = self._strip_punctuation(correct_norm)

            if user_base == correct_base:
                # Основа совпадает, значит проблема только в знаках препинания
                issues = []

                # Проверяем конкретные ошибки пунктуации
                has_user_q = user_norm.endswith('?')
                has_correct_q = correct_norm.endswith('?')
                has_user_dot = user_norm.endswith('.')
                has_correct_dot = correct_norm.endswith('.')

                if has_correct_q and not has_user_q:
                    issues.append("Не забудьте поставить вопросительный знак в конце вопроса.")
                elif has_user_q and not has_correct_q:
                    issues.append(
                        "Это утвердительное предложение, оно должно заканчиваться точкой, а не вопросительным знаком.")
                elif has_correct_dot and not has_user_dot:
                    issues.append("Не забудьте поставить точку в конце предложения.")

                # Проверяем регистр первого символа (если он есть)
                if user_norm and correct_norm and correct_norm[0].isupper() and user_norm[0].islower():
                    issues.append("Начните предложение с заглавной буквы.")

                feedback = "⚠️ Почти верно, но: " + " ".join(issues) if issues else "⚠️ Проверьте знаки препинания."

                return {
                    "is_correct": True,  # По смыслу верно, но есть оформление
                    "feedback": feedback,
                    "needs_ai": False
                }

        # Уровень 4: Никакое локальное правило не сработало. Нужен ИИ.
        return {
            "is_correct": False,
            "feedback": "",
            "needs_ai": True,
            "user_answer": user_answer,
            "correct_answer": correct_answers_str
        }
