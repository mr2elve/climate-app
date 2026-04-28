import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()


def get_openai_api_key():
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("OPENAI_API_KEY", None)
        except Exception:
            api_key = None

    return api_key


def make_ai_summary(
    city_name,
    selected_station,
    climate_title,
    y_label,
    date_range,
    yearly,
    pos_anom,
    neg_anom,
    gaps,
    stats,
):
    api_key = get_openai_api_key()

    if not api_key:
        return (
            "OPENAI_API_KEY не найден.\n\n"
            "Добавьте ключ в файл `.env` рядом с `app.py`:\n\n"
            "OPENAI_API_KEY=ваш_ключ"
        )

    client = OpenAI(api_key=api_key)
    start_date, end_date = date_range

    gaps_text = (
        gaps.head(10).to_string(index=False)
        if gaps is not None and not gaps.empty
        else "Существенных пропусков не найдено"
    )

    prompt = f"""
Ты аналитик климатических данных. Сделай учебный, но профессионально выглядящий анализ на русском языке.

ВАЖНО:
- Не выдумывай факты.
- Используй только данные ниже.
- Анализируй именно выбранный пользователем период.
- Если год или месяц содержит мало дней, аккуратно укажи это как ограничение интерпретации.
- Не пиши слишком общие фразы типа "климат стабильный", если это не подтверждается данными.
- Не делай медицинских, экологических или политических выводов.
- Пиши понятно, как для отчета по учебному проекту.

Станция: {city_name} ({selected_station})
Тип данных: {climate_title}
Единица измерения: {y_label}
Период анализа: {start_date} — {end_date}

Общая статистика:
{stats}

Рейтинг лет по фактическому значению:
{yearly.head(10).to_string(index=False)}

Самые положительные месячные аномалии:
{pos_anom.head(10).to_string(index=False)}

Самые отрицательные месячные аномалии:
{neg_anom.head(10).to_string(index=False)}

Периоды без данных:
{gaps_text}

Сделай анализ в такой структуре:

1) Краткое резюме периода
2) Анализ по годам
3) Анализ месячных аномалий
4) Экстремальные и необычные значения
5) Качество данных
6) Итоговый вывод

Требования:
- Пиши конкретно.
- Используй числа из данных.
- Не больше 700 слов.
- Без лишней воды.
"""

    try:
        response = client.chat.completions.create(
            model="gpt-5-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Ты климатолог и аналитик данных. "
                        "Пишешь аккуратные выводы для учебного Streamlit-проекта. "
                        "Не выдумываешь факты и не делаешь чрезмерных выводов."
                    ),
                },
                {"role": "user", "content": prompt},
            ],
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"Ошибка при обращении к OpenAI API:\n\n{e}"