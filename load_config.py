# constants.py
import os
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

# 환경변수에서 키 불러오기
UPSTAGE_API_KEY = os.getenv("UPSTAGE_API_KEY") or ""
LLAMA_MY_API_KEY = os.getenv("LLAMA_MY_API_KEY") or ""
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY") or ""

# 키가 비어있을 경우 경고
for key, value in {
    "UPSTAGE_API_KEY": UPSTAGE_API_KEY,
    "LLAMA_MY_API_KEY": LLAMA_MY_API_KEY,
    "OPENAI_API_KEY": OPENAI_API_KEY,
}.items():
    if not value or value == "":
        print(f"[WARN] 환경변수 {key}가 설정되지 않았습니다.")
