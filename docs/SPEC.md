# JobFit 사양서

기준 문서: `docs/기획서.md`. 2026-12-23 승인. **[미정]** 표시는 아직 정하지 않은 항목이며, 정하기 전에는 구현에 쓰지 않는다.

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
- 주요업무에만 나온 기술은 `required`로 한다.
- `max_tokens`는 임시값 4000을 쓰고 토큰 측정 후 정한다. 짧은 가상 샘플(입력 668~750토큰)의 출력은 128~192토큰이었다. **[미정]**

### 입력 정제와 상한

- 정제 후 글자 수 상한: 포트폴리오 20,000자, 공고 8,000자. 넘으면 잘라서 진행하고 안내한다.
- 공고는 이스케이프 문자와 HTML 태그를 걷어낸다. 포트폴리오는 공백과 제어 문자만 정리한다.

### 근거 검증 (1단계)

- `evidence`가 원문에 있어야 한다. 없으면 그 기술을 결과에서 제외한다.
- 비교 전에 양쪽의 연속된 공백과 줄바꿈을 공백 하나로 바꾼다.
- 포트폴리오의 원문은 마스킹한 뒤의 텍스트다.
- 원문은 정제와 상한을 적용한 글, 곧 모델에 보낸 글을 쓴다.

### 근거 판정 (2단계, 포트폴리오만)

서버가 NLI 점수로 `evidence_status`를 붙인다. 공고 기술에는 붙이지 않는다.

| 값 | 뜻 |
| :-- | :-- |
| `confirmed` | 점수가 기준값 이상 |
| `weak` | 점수가 기준값 미만 ("근거 약함") |
| `unchecked` | NLI 모델 로딩에 실패해 판정하지 않음. 안내를 표시한다. |

- 가설 문구: "작성자는 {기술}(으)로 기능을 구현했다."
- 기준값은 임시로 0.5를 쓰고, 라벨 데이터로 정한다(후보 0.4~0.7). **[미정]**
- `weak` 기술은 삭제하지 않는다. 기술 확인 화면에서 기본으로 선택(포함)되어 있고, 사용자가 뺄 수 있다.
- 포함한 `weak` 기술은 일치율과 "강조할 기술"에 모두 넣고 "근거 약함"을 표시한다.

## 2. 비교와 집계

### 일치율

```
일치율(%) = 보유 점수 ÷ 전체 점수 × 100
필수 기술 = 2점, 우대 기술 = 1점
```

- 정수로 반올림한다(0.5는 올림).
- 정규화한 이름이 같은 기술은 한 번만 센다. 필수와 우대에 모두 있으면 필수로 센다.
- 포트폴리오에서 같은 기술의 근거가 여러 개면 `confirmed`인 것을 우선한다.
- 공고에서 기술을 하나도 찾지 못하면 그 회사는 결과에서 제외하고 사유를 표시한다.
- 사용자가 기술 확인 화면에서 직접 추가한 기술은 보유로 계산한다. 근거 문장이 없으므로 "강조할 기술"에서는 제외한다.

예: 필수 Java, Spring Boot, MySQL / 우대 Docker 중 Java, Spring Boot, Docker를 보유하면 5 ÷ 7 = 71%.

### 부족 기술 집계

- 한 회사만 요구한 것도 포함해 부족한 기술을 모두 보여 준다.
- 요구한 회사 수를 함께 표시하고, 회사 수가 많은 순으로 정렬한다.

## 3. 기술 별칭 사전

대소문자와 앞뒤 공백은 무시한다. 사전에 없는 이름은 그대로 둔다.

| 대표 이름 | 별칭 |
| :-- | :-- |
| Spring | Spring Boot, SpringBoot, Spring Framework, 스프링, 스프링부트, Boot |
| 전자정부프레임워크 | 전자정부프레임웍, 전자정부 프레임워크, eGovFrame, eGovFramework, 전자정부프레임워크(eGovFrame) |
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
| AWS | Amazon Web Services, AWS EC2, EC2, AWS S3, S3, AWS RDS, RDS, AWS Lightsail, Lightsail |
| Docker | 도커 |
| Kubernetes | k8s, 쿠버네티스 |
| Git | 깃 |

## 4. 내보내기 파일 (JSON)

```json
{
  "app": "jobfit",
  "version": 1,
  "portfolio_skills": [
    {
      "name": "Spring",
      "evidence": "Spring Boot로 REST API를 구현했습니다.",
      "evidence_status": "confirmed",
      "included": true
    }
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

- 일치율, 부족 기술, 강조 기술, 부족 기술 집계는 저장하지 않고 불러올 때 다시 계산한다.
- PDF, 추출한 전체 텍스트, 전사문, 이름은 넣지 않는다.
- 사용자가 추가한 기술은 `evidence`와 `evidence_status`가 `null`이다.
- 근거 문장에 포트폴리오 원문이 들어가므로 "본인만 보관" 안내를 표시한다.
- `app`, `version`, 필드 형식이 맞지 않으면 오류를 안내하고 복원하지 않는다.

## 5. 이미지 공고 검증

1. 모델이 이미지를 글자로 옮긴다(전사).
2. 사용자가 전사문을 화면에서 확인하고 수정한다.
3. 확정한 전사문에서 기술을 추출하고, 그 글을 기준으로 근거를 검증한다.
4. 결과에 "이미지 전사 기준"이라고 표시한다.

- 전사 오류 자체는 걸러내지 못한다.
- 전사문은 서버에 저장하지 않고 브라우저가 보관한다.
- 이미지를 전체로 보낼지, 세로로 나눌지, 윗부분만 보낼지는 정확도와 토큰 측정 후 정한다. **[미정]**
