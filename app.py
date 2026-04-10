import streamlit as st
import urllib.request
import json
import pandas as pd
from datetime import datetime, timedelta

# 1. 웹사이트의 기본 설정 (제목, 레이아웃 등)
st.set_page_config(page_title="키워드 분석 앱", page_icon="🔍", layout="wide")

st.title("📊 네이버 키워드 트렌드 분석기")
st.markdown("키워드의 검색 트렌드를 아주 쉽게 확인해보세요!")

# 2. 왼쪽 사이드바에 API 키를 입력받는 공간 만들기
with st.sidebar:
    st.header("🔑 API 키 설정")
    st.markdown("네이버 개발자 센터에서 발급받은 키를 입력하세요.")
    client_id = st.text_input("Client ID", type="password")
    client_secret = st.text_input("Client Secret", type="password")

# 3. 사용자로부터 검색할 키워드 입력받기
keyword = st.text_input("🔍 분석할 키워드를 입력하세요 (예: 파이썬, 여행)", "파이썬")

# 4. '데이터 확인하기' 버튼을 눌렀을 때 실행될 동작
if st.button("데이터 확인하기"):
    # API 키를 입력하지 않았을 때의 경고 메시지
    if not client_id or not client_secret:
        st.error("👈 왼쪽 사이드바에 API 키(Client ID와 Secret)를 먼저 입력해주세요!")
    else:
        # 오늘 날짜를 기준으로 최근 30일 데이터 요청하기
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        url = "https://openapi.naver.com/v1/datalab/search"
        body = {
            "startDate": start_date.strftime("%Y-%m-%d"),
            "endDate": end_date.strftime("%Y-%m-%d"),
            "timeUnit": "date",
            "keywordGroups": [{"groupName": keyword, "keywords": [keyword]}],
        }
        
        # 네이버 서버에 정중하게 데이터를 요청하는 함수
        def get_data(body_dict):
            req = urllib.request.Request(url)
            req.add_header("X-Naver-Client-Id", client_id)
            req.add_header("X-Naver-Client-Secret", client_secret)
            req.add_header("Content-Type", "application/json")
            try:
                response = urllib.request.urlopen(req, data=json.dumps(body_dict).encode("utf-8"))
                rescode = response.getcode()
                if rescode == 200:
                    return json.loads(response.read().decode("utf-8"))
            except Exception as e:
                st.error(f"데이터를 가져오는 중 오류가 발생했습니다. API 키가 정확한지 확인해주세요! (오류내용: {e})")
            return None

        # 데이터를 불러오는 동안 로딩 표시 띄우기
        with st.spinner('데이터를 분석하는 중입니다...'):
            data = get_data(body)
            
            # 데이터를 성공적으로 받아왔다면 그래프로 그리기
            if data and data['results'][0]['data']:
                # 복잡한 데이터를 표(DataFrame) 형태로 예쁘게 정리
                df = pd.DataFrame(data['results'][0]['data'])
                df.rename(columns={'period': '날짜', 'ratio': '검색 트렌드(상대적 비율)'}, inplace=True)
                df.set_index('날짜', inplace=True)
                
                # 화면에 그래프 출력
                st.subheader(f"📈 '{keyword}' 최근 1개월 검색 트렌드")
                st.line_chart(df)
            elif data:
                st.warning("해당 키워드의 검색 데이터가 충분하지 않습니다. 다른 키워드를 입력해 보세요.")
