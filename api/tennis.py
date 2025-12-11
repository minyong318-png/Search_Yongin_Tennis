from flask import Response
import asyncio
import sys
import os
from datetime import datetime

# --------- 경로 처리 (Vercel Serverless에서 필수) ---------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 상위 디렉토리를 import 경로에 추가
sys.path.append(os.path.join(BASE_DIR, ".."))

from api.yongin.tennis_core import run_all


# 템플릿 경로
TEMPLATE_PATH = os.path.join(BASE_DIR, "..", "templates", "ios_template.html")


# --------- 안전한 asyncio 실행 함수 (Vercel 호환) ---------
async def fetch_data():
    return await run_all()


def run_async(coro):
    """Vercel Serverless 환경에서도 안전하게 async 실행"""
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    if loop.is_running():
        # 이미 실행 중인 이벤트 루프라면 새 루프를 만들어 실행
        new_loop = asyncio.new_event_loop()
        return new_loop.run_until_complete(coro)
    else:
        return loop.run_until_complete(coro)


# ----------------------------------------------------------
# 메인 핸들러
# ----------------------------------------------------------
def handler(request):
    try:
        facilities, availability = run_async(fetch_data())
        html = build_html(facilities, availability)

        return Response(html, mimetype="text/html", status=200)

    except Exception as e:
        return Response(
            f"<h1>Error</h1><pre>{str(e)}</pre>",
            mimetype="text/html",
            status=500,
        )


# ----------------------------------------------------------
# HTML 빌더
# ----------------------------------------------------------
def build_html(facilities, availability):

    # 템플릿 로드
    with open(TEMPLATE_PATH, encoding="utf-8") as f:
        template = f.read()

    content = ""

    for rid, info in facilities.items():
        title = info["title"]
        location = info["location"]
        dates = availability.get(rid, {})

        card = f"""
        <div class="court-card" data-title="{title}" data-location="{location}">
            <div class="court-title">{title}</div>
            <div class="court-location">{location}</div>
        """

        for date_val, times in sorted(dates.items()):
            card += f"""
            <div class="date-section">
                <div class="date-header">{date_val}</div>
            """

            for t in times:
                card += f'<div class="time-slot">{t.get("timeContent")}</div>'

            card += "</div>"

        card += "</div>"
        content += card

    html = template.replace("<!-- Python이 채움 -->", content)
    return html
