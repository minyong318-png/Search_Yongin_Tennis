from flask import Response
import asyncio
from yongin.tennis_core import run_all
from datetime import datetime

def handler(request):
    try:
        facilities, availability = asyncio.run(run_all())

        html = build_html(facilities, availability)
        return Response(html, mimetype="text/html", status=200)

    except Exception as e:
        return Response(f"<h1>Error</h1><p>{e}</p>", mimetype="text/html")


def build_html(facilities, availability):

    # 1. iOS 템플릿 읽기
    with open("templates/ios_template.html", encoding="utf-8") as f:
        template = f.read()

    content = ""
    for rid, info in facilities.items():
        title = info["title"]
        location = info["location"]
        dates = availability.get(rid, {})

        card = f"""
        <div class="court-card">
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

    # 2. iOS 템플릿 안에 데이터 주입
    html = template.replace("<!-- Python이 채움 -->", content)

    return html
