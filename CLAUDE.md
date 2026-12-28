<!-- JobFit/CLAUDE.md -->
# JobFit — Claude 작업 지침

## 프로젝트
지원 희망 회사의 채용공고 링크 여러 개를 입력하면, 내 포트폴리오(PDF)와 비교해 회사별 준비된/부족한 기술, 일치율, 회사별 이력서 강조 기술, 공통 부족 기술을 보여 주는 Django 웹 서비스.
상세 기획: `docs/기획서.md` (개발 중 이 문서와 어긋나면 임의로 바꾸지 말고 먼저 물어볼 것)

## 스택 (확정)
- Django(Template + HTML/CSS + JavaScript), DB 없음 (서버에 개인정보 저장 금지)
- AI: 기술 추출은 Claude API. 기본 모델 claude-haiku-5-5, 비교용 claude-sonnet-5-5
- 근거 판정: Hugging Face 한국어 NLI 모델(후보 pongjin/roberta_with_kornli), CPU 추론. 가설 문구는 "작성자는 {기술}(으)로 기능을 구현했다." 기준값은 라벨 데이터로 정하며 아직 미정(후보 0.4~0.7). 모델 로딩에 실패하면 이 단계를 건너뛰고 안내를 표시한다 (`docs/NLI_선정이유.md`)
- PDF: pdfplumber (후보 pypdf) / 이미지: Pillow / 결과 이미지: html-to-image (후보 html2canvas)
- 공고 읽기: requests + BeautifulSoup. 잡코리아는 본문 글자, 사람인은 본문 이미지
- 배포: Vercel (Hobby, Python 3.12 이상, 요청 본문 4.5MB, 함수 500MB, 최대 300초). 대안 Render. NLI가 이 한도 안에 올라가는지는 확인 안 됨: 개발 초기에 측정하고, 안 되면 Claude 재확인으로 대체하거나 배포 환경을 바꾼다.
- 로그인, 회원가입은 사용하지 않는다.

## 절대 규칙
1. API 키·비밀번호는 코드, 채팅, 커밋, 로그에 넣지 않는다. `.env`와 배포 환경변수에서만 읽는다.
2. 포트폴리오 PDF, 추출 텍스트, 공고 내용, 공고 링크, 분석 결과를 서버에 저장하지 않는다 (파일, DB, 세션, 로그 모두). 메모리에서만 처리한다.
3. 비교와 집계는 코드로 한다. Claude에는 기술 추출만 시키고 출력은 짧게(max_tokens 제한).
4. 모델이 낸 근거 문장은 원문에 실제로 있는지 코드로 검증한다(1단계). 포트폴리오 근거는 NLI 모델로 기술 사용을 뒷받침하는지 추가 판정하고 "근거 약함"은 삭제하지 않고 표시만 한다(2단계). 이미지 공고는 전사 텍스트 기준 (기획서 한계 항목 참조).
5. 모르는 것은 지어내지 말고 "확인 안 됨"으로 표시하고 물어본다.
6. 사이트 읽기 규칙, 요청 크기 상한(4.5MB 이하), 접속 비밀번호 확인은 우회하지 않는다.
   - 허용 도메인(jobkorea.co.kr, saramin.co.kr, 사람인 이미지 서버) 밖의 주소에는 접속하지 않는다. 요청 주소는 공고 번호만으로 구성하고 링크의 추적용 값은 쓰지 않는다. (SSRF 방지)
   - 접속 비밀번호가 틀리면 Claude API를 호출하지 않는다.
7. 포트폴리오 텍스트는 개인정보 마스킹을 거친 뒤에만 Claude API로 보낸다.

## 작업 방식
- 한 번에 BACKLOG.md의 작업 1개만 한다. 시작 전 Plan 모드로 계획을 먼저 보여 주고 승인을 받는다.
- 완료 조건(테스트)을 먼저 작성하고, 통과하면 완료로 표시한다. 테스트 없이 "된 것 같다"로 끝내지 않는다.
- 진행 기록: 작업을 시작, 완료, 중단할 때마다 `BACKLOG.md`를 바로 갱신한다. 무엇이 끝났고, 어디서 막혔고, 왜 늦어지는지 BACKLOG만 보고 알 수 있어야 한다.
  - 파트(준비, 1순위, 2순위 등)별로 체크리스트를 유지한다. `[x]` 완료, `[ ]` 미완료, `[!]` 막힘.
  - 각 작업 줄 형식: `- [ ] 작업 | 브랜치 | 완료 조건 | 주의사항`
  - `[!]`로 바꿀 때는 주의사항에 막힌 이유와 필요한 결정을 적는다. 지체되는 작업은 원인을 한 줄로 적는다.
  - `[x]`는 완료 조건(테스트)이 통과한 뒤에만 표시한다.
  - 기존 BACKLOG 줄에는 주의사항 칸이 없다. 해당 작업을 건드릴 때 함께 추가한다.
- 문서: README는 세 시점에 나눠 갱신한다. (1) `feat/django-skeleton` 직후 실행·테스트 방법, (2) `feat/result-page` 후 주요 기능과 사용법, (3) 발표 직전 배포 주소·스택·한계 최종 정리. 개발 중 겪은 문제와 해결 과정은 `docs/TROUBLESHOOTING.md`에 별도로 기록한다.
- 브랜치: `develop`에서 `feat/<이름>` 또는 `fix/<이름>`을 만든다. main에는 배포 직전에만 올린다. 병합은 PR로 하고 리뷰는 사람이 한다.
- 커밋: `git commit -m "type: 제목" -m "본문 한 줄"`
  - 커밋 전에 `cm:cm` 스킬로 메시지를 만든다. 스킬은 명령만 제시하므로 실제 커밋은 그 명령으로 직접 실행한다.
  - type은 훅(commit-format-guard)의 허용 목록을 기준으로 정한다: feat, fix, refactor, docs, style, test, chore, perf, build, ci
  - 스킬의 type 목록(feat, fix, docs, style, refactor, test, chore)에는 perf, build, ci가 없다. 이 셋이 필요하면 스킬이 제시한 type을 훅 목록에 맞춰 직접 고친다.
  - 스킬이 허용하는 `feat!:` 형식은 훅이 막으므로 쓰지 않는다.
  - 훅은 첫 번째 `-m`의 제목만 검사한다. 형식이 틀리면 커밋이 차단된다.
- 코드를 보여 줄 때는 파일별 코드블록으로, 첫 줄에 파일 경로 주석, 추가·수정한 줄에는 주석 표시.

## 명령어
- 설치: `python -m venv .venv` 후 `pip install -r requirements.txt`
- 실행: `python manage.py runserver`
- 테스트: `python manage.py test` (`.env`에 `DJANGO_SECRET_KEY`가 있어야 한다)
- 점검: `python manage.py check`, `python manage.py makemigrations`("No changes detected"여야 한다)

## 미정 (임의로 정하지 말 것)
- NLI 기준값(임시 0.5), `max_tokens`(임시: 추출 4000, 전사 8000)
- 위 항목은 `docs/SPEC.md`에 사용자와 함께 정한 뒤 구현한다. 일치율 식, JSON 스키마, 별칭 사전, 내보내기 형식, 이미지 공고 검증, 이미지 입력 방식(세로 분할)은 `docs/SPEC.md`를 따른다.