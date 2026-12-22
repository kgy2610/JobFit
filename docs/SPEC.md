# JobFit 사양서 (초안)

기준 문서: `docs/기획서.md`. **[확인 필요]** 표시는 아직 승인되지 않은 제안이다.

## 1. 모델 추출 응답 JSON

모델은 추출만 한다. 정규화, 검증, 비교, 집계는 코드가 한다.

### 포트폴리오

```json
{
  "skills": [
    { "name": "Spring Boot", "evidence": "Spring Boot로 REST API를 구현했습니다." }
  ]
}
```

### 채용공고

```json
{
  "skills": [
    { "name": "Java", "type": "required", "evidence": "Java 개발 경험 2년 이상" },
    { "name": "Docker", "type": "preferred", "evidence": "Docker 사용 경험 우대" }
  ]
}
```

| 필드 | 규칙 |
| :-- | :-- |
| `name` | 빈 문자열이 아닌 기술명 |
| `type` | `required`(자격요건) 또는 `preferred`(우대사항) |
| `evidence` | 입력 글에서 그대로 옮긴 한 문장 |

- 형식이 맞지 않는 항목은 버린다. JSON 파싱에 실패하면 오류 안내를 표시한다.
- 주요업무에만 나온 기술은 `required`로 한다. **[확인 필요]**
- `max_tokens` 값은 토큰 측정 후 정한다. **[확인 필요]**

### 근거 검증

- `evidence`가 원문에 있어야 한다. 없으면 그 기술을 결과에서 제외한다.
- 비교 전에 양쪽의 연속된 공백과 줄바꿈을 공백 하나로 바꾼다. **[확인 필요]**
- 포트폴리오의 원문은 마스킹한 뒤의 텍스트다.

## 2. 일치율

```
일치율(%) = 보유 점수 ÷ 전체 점수 × 100
필수 기술 = 2점, 우대 기술 = 1점
```

- 정수로 반올림한다(0.5는 올림). **[확인 필요]**
- 정규화한 이름이 같은 기술은 한 번만 센다. 필수와 우대에 모두 있으면 필수로 센다.
- 공고에서 기술을 하나도 찾지 못하면 그 회사는 결과에서 제외하고 사유를 표시한다.
- 사용자가 기술 확인 화면에서 직접 추가한 기술은 보유로 계산한다. 근거 문장이 없으므로 "강조할 기술"에서는 제외한다. **[확인 필요]**

예: 필수 Java, Spring Boot, MySQL / 우대 Docker 중 Java, Spring Boot, Docker를 보유하면 5 ÷ 7 = 71%.

### 공통 부족 기술

- 2개 이상 회사에서 부족한 기술을 요구한 회사 수와 함께 보여 준다. **[확인 필요]**

## 3. 기술 별칭 사전 (초안) [확인 필요]

대소문자와 앞뒤 공백은 무시한다. 사전에 없는 이름은 그대로 둔다.

| 대표 이름 | 별칭 |
| :-- | :-- |
| Spring | Spring Boot, SpringBoot, Spring Framework, 스프링, 스프링부트 |
| Java | 자바 |
| JavaScript | JS, 자바스크립트 |
| TypeScript | TS, 타입스크립트 |
| Python | 파이썬 |
| Django | 장고 |
| React | React.js, ReactJS, 리액트 |
| Vue | Vue.js, VueJS |
| Node.js | Node, NodeJS |
| MySQL | My SQL |
| PostgreSQL | Postgres |
| AWS | Amazon Web Services |
| Docker | 도커 |
| Kubernetes | k8s, 쿠버네티스 |
| Git | 깃 |

## 4. 내보내기 파일 (JSON)

```json
{
  "app": "jobfit",
  "version": 1,
  "portfolio_skills": [
    { "name": "Spring", "evidence": "Spring Boot로 REST API를 구현했습니다." }
  ],
  "companies": [
    {
      "label": "회사 X",
      "from_image": false,
      "skills": [
        { "name": "Java", "type": "required", "evidence": "Java 개발 경험 2년 이상" }
      ],
      "excluded_reason": null
    }
  ]
}
```

- 일치율, 부족 기술, 강조 기술, 공통 부족 기술은 저장하지 않고 불러올 때 다시 계산한다. **[확인 필요]**
- PDF, 추출한 전체 텍스트, 전사문, 이름은 넣지 않는다.
- 사용자가 추가한 기술은 `evidence`가 `null`이다.
- 근거 문장에 포트폴리오 원문이 들어가므로 "본인만 보관" 안내를 표시한다.
- `app`, `version`, 필드 형식이 맞지 않으면 오류를 안내하고 복원하지 않는다.

## 5. 이미지 공고 검증

1. 모델이 이미지를 글자로 옮긴다(전사).
2. 사용자가 전사문을 화면에서 확인하고 수정한다.
3. 확정한 전사문에서 기술을 추출하고, 그 글을 기준으로 근거를 검증한다.
4. 결과에 "이미지 전사 기준"이라고 표시한다.

- 전사 오류 자체는 걸러내지 못한다.
- 전사문은 서버에 저장하지 않고 브라우저가 보관한다.
