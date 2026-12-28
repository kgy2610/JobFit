# 트러블슈팅

개발 중 겪은 문제와 해결 과정을 기록한다. 형식: 증상, 원인, 해결, 남은 것.

## 1. commit-format-guard 훅이 커밋이 아닌 명령을 차단함 (2026-12-22)

**증상**
`feat/access-password` 작업에서 문서를 고치는 `python - <<'EOF' ... EOF` 스크립트와 `git commit`을 한 명령으로 묶어 실행하자 아래 오류로 차단되었다. 이 명령에서는 커밋도, 문서 수정도 실행되지 않았다.

```
commit blocked: 제목이 'type: 제목' 형식이 아닙니다 -> 'p="README.md"'
```

**원인**
`commit_format_guard.py`가 두 단계로 동작한다.
1. 명령 어딘가에 `git commit`이 있으면 검사 대상으로 본다. (`GIT_COMMIT` 정규식)
2. 커밋 제목을 찾을 때 `-m` 옵션보다 먼저 heredoc 본문(`<<'EOF'` 이후)을 찾고, 있으면 그 첫 줄을 제목으로 쓴다. (`extract_message`)

그래서 `python - <<'EOF'`의 첫 줄 `p="README.md"`를 커밋 제목으로 읽었고, 형식이 틀렸다고 판단했다. 훅은 heredoc이 `git commit`에 속한 것인지 확인하지 않는다.

**해결 (우회)**
문서 수정 명령과 `git commit` 명령을 나눠서 실행했다. 훅은 수정하지 않았다.

**남은 것**
- 훅은 heredoc을 `git commit`에 붙은 것(예: `git commit -F - <<'EOF'`)일 때만 메시지로 보도록 고칠 수 있다. 훅은 별도 폴더(`14_claude/02_hook`)에서 관리하므로 이 레포에서는 고치지 않았다.
- 고칠 때는 `-m`으로 쓴 일반 커밋, heredoc 커밋, 커밋과 무관한 heredoc이 섞인 명령을 각각 테스트해야 한다.
- 지금은 "한 명령에 heredoc과 `git commit`을 같이 쓰지 않는다"로 피한다.

## 2. Vercel 첫 배포에서 Django entrypoint를 찾지 못함 (2026-12-23)

**증상**
Vercel에서 저장소를 Import한 뒤 배포가 아래 오류로 실패했다.

```
Error: [DJANGO_ENTRYPOINT_NOT_FOUND] No Django entrypoint found.
```

**원인**
Import 직후의 배포는 기본 브랜치 `main`을 사용한다. 이때 `main`에는 문서와 `requirements.txt`만 있고 Django 코드(`manage.py`, `config/`)가 없었다.

**해결**
Django 코드가 있는 `feat/deploy`를 push해 Preview를 만들었다. 코드나 설정은 고치지 않았고, Preview에서 비밀번호 화면이 열렸다.

**남은 것**
- 없음. `main` 병합 후 Production에서 비밀번호 화면을 확인했다.

## 3. 잡코리아가 프로그램 요청에 차단 페이지를 보냄 (2026-12-23)

### 증상
공고 주소를 `requests` 기본 설정으로 요청하면 상태 200과 함께 '보안정책 ... 접속이 일시적으로 제한' 페이지가 왔다. 같은 PC의 브라우저에서는 열렸다. 2026-12-21 사전 실험에서는 본문이 읽혔다.

### 원인
확인 안 됨. 기본 `User-Agent`(`python-requests`)가 걸러진 것으로 추정한다.

### 조치
브라우저로 위장하지 않고 `User-Agent: JobFit/0.1`로 서비스 이름을 밝혀 요청하니 본문이 왔다. 읽지 못하면 캡처 이미지 입력을 안내한다. 상태 코드만으로는 차단을 알 수 없어, 본문 제목이 없으면 실패로 처리한다. 배포 서버에서의 접속은 확인하지 못했다.
