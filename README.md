<!-- JobFit/README.md -->
# JobFit

지원 희망 회사의 채용공고 링크를 입력하면, 내 포트폴리오(PDF)와 비교해 회사별 준비된 기술, 부족한 기술, 일치율, 공통 부족 기술을 보여주는 웹 서비스입니다.

- 기획서: `docs/기획서.md`
- 작업 지침: `CLAUDE.md`, 작업 목록: `BACKLOG.md`
- 상태: 개발 중 (2026-12-22 시작, 2026-12-29 발표)

## 개인정보
업로드한 포트폴리오는 서버에 저장하지 않고 메모리에서만 처리합니다.

## 실행 방법
Python 3.12 이상 (개발 환경은 3.14.6, Django 5.2.20에서 확인).

```bash
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # DJANGO_SECRET_KEY 등을 채운다
python manage.py runserver
```

테스트: `python manage.py test`

`DJANGO_SECRET_KEY`가 비어 있으면 `DEBUG=True`일 때만 개발용 값으로 실행되고, 그렇지 않으면 시작 시 오류가 납니다. 운영 배포에서는 `ALLOWED_HOSTS`(쉼표로 구분)도 환경변수로 설정합니다.

`ACCESS_PASSWORD`는 접속 비밀번호입니다. Claude API를 호출하는 요청은 폼 필드 `access_password`로 이 값을 함께 보내야 하고, 틀리거나 `ACCESS_PASSWORD`가 비어 있으면 403으로 거부합니다. 서버는 로그인 상태를 저장하지 않고 요청마다 검사합니다.