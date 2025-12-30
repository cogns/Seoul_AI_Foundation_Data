# PDF to Structured Markdown Parser
### 1. 개요 (Overview)
이 프로젝트는 LlamaParse 라이브러리를 사용하여 PDF 문서를 구조화된 마크다운(Markdown) 텍스트로 변환하는 파서입니다. /data 폴더에 있는 PDF 파일들을 일괄적으로 처리하며, 파싱된 결과물에는 페이지 번호, 페이지별 머리글(Header) 및 바닥글(Footer) 정보가 명시적으로 포함되어 내용의 출처를 쉽게 추적할 수 있습니다.

### 2. 프로젝트 구조 (Project Structure)
```markdown
.
├── /data                 # PDF 입력 파일들을 위치시키는 디렉토리
│   └── example.pdf
├── /test                  # 테스트 코드를 위한 디렉토리
├── load_config.py          # 프로젝트에서 사용되는 API Key 조회
├── logger.py               # 로깅 관련 설정
├── parser.py               # 메인 파싱 실행 스크립트
├── requirements.txt        # 프로젝트 의존성 패키지 목록
├── .env                    # 환경 변수 정의
└── utils.py                # 보조 유틸리티 함수
```
### 3. 사전 요구사항 (Prerequisites)
- Python 3.10
- Llama Cloud API Key (constants.py에 정의되어 있어야 합니다)

### 4. 설치 및 설정 (Installation & Setup)
프로젝트를 실행하기 위해 로컬 환경에 다음 단계를 따라 설정합니다.

가상환경 생성 및 활성화

```bash
# Python 3.10을 사용하여 가상환경 생성
py -3.10 -m venv venv

# 가상환경 활성화 (macOS / Linux)
source venv/bin/activate

# 가상환경 활성화 (Windows)
.\venv\Scripts\activate
```

의존성 패키지 설치
  requirements.txt 파일에 명시된 필수 라이브러리들을 설치합니다.

```bash
pip install -r requirements.txt
```
### 5. 사용 방법 (How to Use)

파싱을 원하는 PDF 파일들을 /data 디렉토리 안에 넣습니다.
프로젝트의 루트 디렉토리에서 아래 명령어를 실행하여 파싱을 시작합니다.
```bash
python parser.py
```
파싱 결과는 parser.py에 정의된 경로에 마크다운(.md) 파일로 저장됩니다.

### 6. 출력 결과 형식 (Output Format)
파싱된 마크다운 텍스트는 각 페이지의 시작과 끝, 그리고 페이지 간 구분이 명확하게 표시됩니다.

***페이지 구분***

- page_prefix: 페이지 시작 부분에 `START OF PAGE: {pageNumber}` 삽입

- page_suffix: 페이지 끝 부분에 `END OF PAGE: {pageNumber}` 삽입

- page_header_prefix/suffix: 페이지 머리글을 `[PAGE Header]` 태그로 감쌈

- page_footer_prefix/suffix: 페이지 바닥글을 `[PAGE Footer]` 태그로 감쌈

- page_separator: 페이지 사이에 ---------- {pageNumber} ------------ 구분선 삽입

출력 예시:

text
`START OF PAGE: 1`
`[PAGE Header]`...1페이지 머리글 내용...`[/PAGE Header]`

...1페이지의 본문 내용이 마크다운 형식으로 변환되어 여기에 위치합니다...

`[PAGE Footer]`...1페이지 바닥글 내용...`[/PAGE Footer]`
`END OF PAGE: 1`

---------- 2 ------------

`START OF PAGE: 2`
`[PAGE Header]`...2페이지 머리글 내용...`[/PAGE Header]`

...2페이지의 본문 내용...