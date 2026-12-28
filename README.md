<!-- JobFit/README.md -->
# JobFit

지원 희망 회사의 채용공고 링크를 입력하면, 내 포트폴리오(PDF)와 비교해 회사별 준비된 기술, 부족한 기술, 일치율, 공통 부족 기술을 보여주는 웹 서비스입니다.

- 기획서: `docs/기획서.md`
- 작업 지침: `CLAUDE.md`, 작업 목록: `BACKLOG.md`
- 배포: https://job-fit-theta.vercel.app/ (접속 비밀번호 필요)
- 기간: 2026-12-22 시작, 2026-12-29 발표

## 스택
- Django 5.2 (템플릿, HTML/CSS/JavaScript), DB 없음
- 기술 추출과 이미지 전사: Claude API (claude-haiku-5-5)
- 근거 판정: Hugging Face `pongjin/roberta_with_kornli`, CPU 추론
- pdfplumber, Pillow, requests + BeautifulSoup
- 배포: Vercel

## 개인정보
업로드한 포트폴리오는 서버에 저장하지 않고 메모리에서만 처리합니다.

## 주요 기능
- 포트폴리오 PDF에서 개인정보를 가린 뒤 기술과 근거 문장 추출, 사용자가 목록 수정
- 잡코리아 공고 링크(최대 5개)에서 요구 기술 추출
- 회사별 일치율, 준비된 기술, 부족한 기술, 이력서에 강조할 기술
- 여러 회사에 공통으로 부족한 기술
- 이미지 공고는 캡처를 올려 비교, 링크 공고는 결과에서 지원 페이지 열기

## 사용법
1. 접속 비밀번호를 입력합니다.
2. 가릴 이름을 적고 포트폴리오 PDF를 올립니다.
3. 추출된 기술을 확인하고 고칩니다. 빠진 기술은 직접 추가합니다.
4. 잡코리아 공고 링크를 하나씩 추가합니다. 이미지 공고는 캡처를 첨부하거나 Ctrl+V로 붙여넣고, 읽은 글을 확인한 뒤 추가합니다.
5. "비교하기"를 누릅니다. 링크로 추가한 공고는 결과의 "지원하러 가기"로 열 수 있습니다.

## 한계
- 근거 문장이 있는지만 확인하며 실력을 평가하지 않습니다.
- 마스킹은 완전하지 않습니다. 학교명, 회사명 등은 가리지 않습니다.
- 이미지 공고와 사람인 공고는 링크로 읽지 못합니다. 캡처 이미지를 올리면 글자를 옮겨 적어 비교하며, 옮겨 적은 글의 정확도는 측정하지 않았습니다.
- 결과는 브라우저에만 있어 새로고침하면 사라집니다. 결과 저장·불러오기와 결과 이미지 저장은 만들지 않았습니다.
- 근거 판정은 가상 문장 30쌍으로만 비교했습니다(`docs/근거판정_비교결과.md`, 기준값 0.5). 이 자료에서는 Claude 재확인이 NLI보다 적게 틀렸습니다. 추출 정확도는 평가하지 않았습니다.

## 실행 방법
Python 3.12 이상 (개발 환경은 3.14.6, Django 5.2.20에서 확인).

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # DJANGO_SECRET_KEY 등을 채우고, 로컬에서는 DEBUG=True
python manage.py runserver
```

테스트: `python manage.py test`

`DJANGO_SECRET_KEY`가 비어 있으면 `DEBUG=True`일 때만 개발용 값으로 실행되고, 그렇지 않으면 시작 시 오류가 납니다. 운영 배포에서는 `ALLOWED_HOSTS`(쉼표로 구분)도 환경변수로 설정합니다.

`ACCESS_PASSWORD`는 접속 비밀번호입니다. Claude API를 호출하는 요청은 폼 필드 `access_password`로 이 값을 함께 보내야 하고, 틀리거나 `ACCESS_PASSWORD`가 비어 있으면 403으로 거부합니다. 서버는 로그인 상태를 저장하지 않고 요청마다 검사합니다.