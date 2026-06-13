import os
import json
from typing import Optional
from google import genai
from google.genai import types

def call_gemini(prompt: str) -> str:
    client = genai.Client(
        api_key=os.environ.get("GEMINI"),
    )

    model = "gemini-2.5-flash"

    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)],
        ),
    ]

    generate_content_config = types.GenerateContentConfig(
        temperature=1.2,
        max_output_tokens=750,
        thinking_config=types.ThinkingConfig(thinking_budget=-1),
        system_instruction=[
            types.Part.from_text(text="""당신은 음식 추천 AI입니다.
사용자의 최근 식사 기록과 선호도를 바탕으로 메뉴를 추천해주세요.
반드시 JSON 형식으로만 응답하고 다른 말은 하지 마세요."""),
        ],
    )

    result = ""
    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        if chunk.text:
            result += chunk.text

    return result


def get_menu_recommendations(
    avoid_foods: Optional[str] = "",
    mood: Optional[str] = "",
    recent_meals: Optional[list] = None
) -> dict:

    recent_str = ", ".join(recent_meals) if recent_meals else "없음"
    prompt = f"""
    아래 조건에 맞는 메뉴 4가지를 추천해주세요.

    - 피하고 싶은 음식: {avoid_foods or '없음'}
    - 원하는 느낌: {mood or '상관없음'}
    - 최근 먹은 음식(중복 피하기): {recent_str}

    반드시 아래 JSON 형식으로만 답해주세요:
    {{
        "recommendations": [
            {{"name": "음식이름", "emoji": "이모지", "reason": "추천 이유 한 줄"}},
            {{"name": "음식이름", "emoji": "이모지", "reason": "추천 이유 한 줄"}},
            {{"name": "음식이름", "emoji": "이모지", "reason": "추천 이유 한 줄"}},
            {{"name": "음식이름", "emoji": "이모지", "reason": "추천 이유 한 줄"}}
        ]
    }}
    """

    try:
        gemini_response = call_gemini(prompt)
        # ```json ``` 같은 마크다운 코드블록 제거
        clean = gemini_response.strip().replace("```json", "").replace("```", "").strip()
        return json.loads(clean)
    except Exception as e:
        print(f"Gemini API 오류: {e}")
        # 실패 시 하드코딩 폴백
        return {
            "recommendations": [
                {"name": "비빔밥", "emoji": "🍚", "reason": "영양 균형 잡힌 한국의 대표 음식이에요"},
                {"name": "김치찌개", "emoji": "🍲", "reason": "언제 먹어도 맛있는 한국의 국민 음식이에요"},
                {"name": "파스타", "emoji": "🍝", "reason": "다양한 소스로 즐길 수 있는 메뉴예요"},
                {"name": "초밥", "emoji": "🍣", "reason": "신선하고 맛있는 일본 요리예요"},
            ]
        }