#!/bin/bash

echo "🎬 Feeldiz NAS Monitor 시작..."
echo "=================================="

# 현재 디렉토리 확인
echo "📍 작업 디렉토리: $(pwd)"

# Python 스크립트 실행
echo "📊 데이터 수집 중..."
python3 nas_monitor.py

# 실행 결과 확인
if [ $? -eq 0 ]; then
    echo "✅ 데이터 수집 완료!"
    
    # 웹 서버 실행
    echo "🌐 웹 서버 시작 (포트 8080)..."
    echo "🔗 브라우저에서 http://localhost:8080/nas_dashboard.html 을 열어주세요."
    echo "⏹  종료하려면 Ctrl+C 를 누르세요."
    echo "=================================="
    
    # 브라우저 자동 열기
    open "http://localhost:8080/nas_dashboard.html"
    
    # 웹 서버 시작
    python3 -m http.server 8080
    
else
    echo "❌ 에러가 발생했습니다. nas_monitor.py를 확인해주세요."
fi

