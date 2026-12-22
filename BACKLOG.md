<!-- JobFit/BACKLOG.md -->
# BACKLOG
형식: `- [ ] 작업 | 브랜치 | 완료 조건(테스트)`. 위에서부터 순서대로 하고, 우선순위는 기획서의 1·2·3순위를 따른다.
완료 조건은 초안이며, 구현 전 Plan 단계에서 함께 다듬는다.

## 준비
- [x] 레포 초기 설정(.gitignore, .env.example, README, docs/기획서.md) | main(최초 1회) | `.env`가 git에 추적되지 않음 (`git status`로 확인) | 완료(2026-12-22). `git check-ignore -v .env`로 `.gitignore:3` 확인
- [x] develop 브랜치 생성 | develop | 원격에 develop 존재 | 완료(2026-12-22)
- [ ] Django 뼈대, DB 없음 설정(세션·인증·admin 앱 제외) | feat/django-skeleton | `python manage.py check` 통과, `makemigrations`가 필요 없음, README 실행·테스트 방법 작성, CLAUDE.md 명령어 항목 확정
- [ ] 접속 비밀번호 확인(환경변수 ACCESS_PASSWORD) | feat/access-password | 비밀번호 없이 접근 시 거부, 맞는 값이면 통과 (테스트 2개)
- [ ] 빈 페이지 배포 | feat/deploy | 배포 주소에서 접속 비밀번호 화면이 열림 (호스트는 선정 시 확정)
- [ ] 사양서 작성 | docs/spec | `docs/SPEC.md`에 JSON 스키마, 일치율 식, 별칭 사전 초안, 내보내기 형식이 있음 (사용자 승인 필요)

## 1순위 (반드시)
- [ ] 기술 추출 프롬프트와 응답 파싱 | feat/extract-skills | 샘플 포트폴리오 텍스트로 스키마에 맞는 JSON을 반환, 모델은 목(mock)으로 테스트
- [ ] 근거 문장 원문 검증 | feat/verify-evidence | 원문에 없는 근거 문장이 있으면 해당 기술이 제거됨 (테스트)
- [ ] 비교·일치율·공통 부족 기술 집계 | feat/compare | 샘플 공고 2~3개로 기대값과 일치 (모델 호출 없이 테스트)
- [ ] PDF 업로드, 텍스트 추출, 개인정보 마스킹 | feat/pdf-masking | 이메일, 전화번호가 마스킹됨, 크기 상한 초과 시 거부, 파일이 디스크에 남지 않음
- [ ] 결과 화면 | feat/result-page | 회사별 결과와 공통 부족 기술이 화면에 표시됨, README에 주요 기능·사용법 추가
- [ ] 잡코리아 링크 읽기 | feat/jobkorea-fetch | 저장한 샘플 HTML에서 본문 섹션만 추출, 실패 시 캡처 이미지 안내

## 2순위 (가능하면)
- [ ] 사람인 링크 → 공고 이미지 읽기 | feat/saramin-image | rec_idx로 이미지 주소를 얻어 전사까지 동작 (실제 접속은 수동 확인, 서버 IP 차단 여부는 확인 안 됨)
- [ ] 공고 캡처 이미지 업로드 | feat/capture-upload | 이미지 크기·용량 상한, 큰 이미지 축소 후 전사

## 3순위 (여유 시)
- [ ] 결과 내보내기/불러오기 | feat/export-import | 내보낸 파일을 불러오면 같은 결과가 복원됨
- [ ] 결과 이미지 저장·복사(근거 문장 제외) | feat/result-image | 한국어 글꼴이 깨지지 않음 (수동 확인)

## 평가·측정
- [ ] 평가 세트 30~50개 라벨링 | (본인 작업) | 정답 파일이 있음
- [ ] haiku와 sonnet 비교, 토큰 측정 | feat/eval | 두 모델의 정확도와 토큰이 표로 정리됨
- [ ] 사용자 테스트 2~3명 | (본인 작업) | 피드백이 기록됨
- [ ] README 최종 정리 | docs/readme-final | 배포 주소, 기술 스택, 한계가 README에 있음 (발표 2026-12-29 전)