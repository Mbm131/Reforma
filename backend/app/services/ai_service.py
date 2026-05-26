import json
from typing import Any

from openai import OpenAI

from app.config import get_settings


FALLBACK_ANALYSIS = {
    "mood_level": 5,
    "stress_level": 5,
    "energy_level": 5,
    "emotional_state": "neutral",
    "detected_topics": [],
    "cognitive_distortions": [],
    "psychological_barriers": [],
    "burnout_risk": "low",
    "sleep_signal": "none",
    "body_signal": "none",
    "recommended_next_step": "Сделать один мягкий шаг: дыхание или короткая прогулка.",
    "needs_checkin": False,
    "checkin_reason": "",
    "confidence": 0.35,
}


def _client() -> OpenAI | None:
    settings = get_settings()
    return OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None


def _heuristic_analysis(user_text: str) -> dict:
    text = user_text.lower()
    analysis = FALLBACK_ANALYSIS.copy()
    tired = any(word in text for word in ["устал", "устала", "нет сил", "выгор", "изнур", "сил нет"])
    anxious = any(word in text for word in ["тревог", "паник", "страш", "нерв"])
    sleep = any(word in text for word in ["сон", "спал", "спала", "не высп"])
    if tired:
        analysis.update(
            energy_level=3,
            mood_level=4,
            stress_level=7,
            emotional_state="tired",
            burnout_risk="medium",
            detected_topics=["fatigue", "energy"],
            recommended_next_step="2 минуты дыхания 4-7-8 и короткая растяжка шеи.",
            needs_checkin=True,
            checkin_reason="low_energy",
            confidence=0.72,
        )
    if anxious:
        analysis.update(
            stress_level=8,
            mood_level=4,
            emotional_state="anxious",
            burnout_risk="medium",
            needs_checkin=True,
            checkin_reason="high_stress",
        )
        analysis["detected_topics"] = sorted(set(analysis["detected_topics"] + ["anxiety", "stress"]))
    if sleep:
        analysis.update(sleep_signal="strong", needs_checkin=True, checkin_reason="sleep_signal")
        analysis["detected_topics"] = sorted(set(analysis["detected_topics"] + ["sleep"]))
    return analysis


def analyze_user_message(user_text: str, current_profile: dict) -> dict:
    client = _client()
    if client is None:
        return _heuristic_analysis(user_text)

    prompt = f"""
Ты анализатор состояния пользователя для wellness-приложения Re:Forma.
Проанализируй сообщение и верни только JSON. Не ставь диагнозов и не делай медицинских назначений.
Если данных мало или видны низкая энергия/стресс/риск выгорания, поставь needs_checkin=true.

Сообщение пользователя:
{user_text}

Текущий профиль:
{json.dumps(current_profile, ensure_ascii=False)}

Верни JSON:
{{
  "mood_level": 1-10,
  "stress_level": 1-10,
  "energy_level": 1-10,
  "emotional_state": "string",
  "detected_topics": [],
  "cognitive_distortions": [],
  "psychological_barriers": [],
  "burnout_risk": "low|medium|high",
  "sleep_signal": "none|weak|strong",
  "body_signal": "none|weak|strong",
  "recommended_next_step": "string",
  "needs_checkin": true|false,
  "checkin_reason": "string",
  "confidence": 0.0-1.0
}}
"""
    try:
        response = client.chat.completions.create(
            model=get_settings().openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        return {**FALLBACK_ANALYSIS, **json.loads(response.choices[0].message.content or "{}")}
    except Exception:
        return _heuristic_analysis(user_text)


def analyze_checkin(user_text: str | None, checkin_result: dict[str, Any], current_profile: dict) -> dict:
    client = _client()
    if client is None:
        return checkin_result

    prompt = f"""
Ты wellness-аналитик Re:Forma. У пользователя уже есть структурированный check-in.
Твоя задача: уточнить интерпретацию, не ставить диагноз и вернуть только JSON.

Исходное сообщение:
{user_text or ""}

Check-in:
{json.dumps(checkin_result, ensure_ascii=False)}

Текущий профиль:
{json.dumps(current_profile, ensure_ascii=False)}

Верни JSON:
{{
  "energy_level": 1-10,
  "stress_level": 1-10,
  "mood_level": 1-10,
  "burnout_risk": "low|medium|high",
  "sleep_signal": "none|weak|strong",
  "body_signal": "none|weak|strong",
  "main_triggers": [],
  "recommended_protocol": "energy_reboot|soft_plan|reflection",
  "confidence": {{
    "energy_level": 0.0-1.0,
    "stress_level": 0.0-1.0,
    "burnout_risk": 0.0-1.0
  }}
}}
"""
    try:
        response = client.chat.completions.create(
            model=get_settings().openai_model,
            messages=[{"role": "user", "content": prompt}],
            response_format={"type": "json_object"},
            temperature=0.2,
        )
        return {**checkin_result, **json.loads(response.choices[0].message.content or "{}")}
    except Exception:
        return checkin_result


def generate_supportive_reply(user_text: str, analysis: dict, profile: dict) -> str:
    client = _client()
    if client is None:
        return (
            "Понимаю. Похоже, сейчас ресурса мало, и телу правда нужен мягкий режим.\n\n"
            "Чтобы не предлагать случайный совет, я могу задать несколько коротких вопросов "
            "и точнее подобрать план на сегодня."
        )

    prompt = f"""
Ты Re:Forma, мягкий AI-помощник по состоянию, энергии и привычкам.
Ответь коротко, тепло, без диагнозов и обещаний лечения. Не используй сложные термины.
Если analysis.needs_checkin=true, предложи короткий check-in, а не окончательный вывод.

Сообщение: {user_text}
Анализ: {json.dumps(analysis, ensure_ascii=False)}
Профиль: {json.dumps(profile, ensure_ascii=False)}
"""
    try:
        response = client.chat.completions.create(
            model=get_settings().openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=220,
        )
        return response.choices[0].message.content or ""
    except Exception:
        return "Слышу тебя. Давай сначала уточним пару вещей, чтобы подобрать не случайный совет."


def generate_checkin_reply(checkin_result: dict[str, Any], profile: dict) -> str:
    client = _client()
    if client is None:
        return (
            "Спасибо, теперь картина понятнее. Это не диагноз, но видно, что ресурса сейчас немного. "
            "На сегодня лучше выбрать мягкий режим восстановления."
        )

    prompt = f"""
Ты Re:Forma. Пользователь завершил короткий check-in.
Сформулируй короткий тёплый итог без диагноза и без медицинских обещаний.
Назови 2-4 факта из check-in и предложи мягкий следующий шаг.

Check-in: {json.dumps(checkin_result, ensure_ascii=False)}
Профиль: {json.dumps(profile, ensure_ascii=False)}
"""
    try:
        response = client.chat.completions.create(
            model=get_settings().openai_model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.6,
            max_tokens=260,
        )
        return response.choices[0].message.content or ""
    except Exception:
        return "Спасибо, теперь я точнее понимаю состояние. Предлагаю мягкий Energy Reboot на сегодня."


def generate_recommendations(profile: dict) -> list[dict]:
    recommendations = [
        {
            "recommendation_type": "exercise",
            "title": "Дыхание 4-7-8",
            "description": "Мягкая дыхательная практика на 2 минуты для переключения состояния.",
            "evidence_level": 3,
            "source_notes": "Wellness-практика саморегуляции, не медицинское лечение.",
        }
    ]
    if profile.get("sleep_signal") == "strong" or profile.get("energy_level", 5) <= 4:
        recommendations.append(
            {
                "recommendation_type": "supplement",
                "title": "Wellness reminder: магний вечером",
                "description": "Это не медицинская рекомендация. Перед приёмом добавок проконсультируйтесь со специалистом.",
                "evidence_level": 2,
                "source_notes": "Опциональное напоминание для обсуждения со специалистом.",
            }
        )
    return recommendations
