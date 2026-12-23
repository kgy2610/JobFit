# NLI 실험 결과 (실행 출력 원문)

- 실행: `python nli_check.py` (GPU 서버, 코드에 device 지정이 없어 CPU로 추론)
- 모델: `pongjin/roberta_with_kornli`
- 스크립트: `experiments/nli_check.py`, 환경: `requirements-nli.txt`
- 해석은 `docs/NLI_선정이유.md`, `docs/기획서.md` 사전 실험 2 참고

각 줄의 값은 함의 확률이다. 열의 의미는 스크립트 기준이다.
- `== 전체 샘플 x 두 문구 비교 ==`: 왼쪽부터 문구 A, 문구 B
- `== 중간 강도 문구 비교 ==`: 왼쪽부터 문구 C, 문구 D, 문구 E
- `== 문구 2 추가 검증 ==`: 문구 D

```text
0.974  Django <- Django 기반 쇼핑몰 API를 구현했다
0.001  Docker <- 배포 환경을 직접 구성했다
0.422  Redis <- 캐시 처리를 개선했다
0.892  Django <- Django, DRF, PostgreSQL 사용
0.004  Redis <- Redis는 사용해 보지 않았다
0.961  Docker <- Docker를 공부 중이다
0.001  PostgreSQL <- MySQL로 스키마를 설계했다
0.805  Spring <- Spring Boot로 REST API를 구현했다
0.811  Spring <- 스프링 프레임워크로 게시판을 개발했다
0.001  Redis <- Django, DRF, PostgreSQL 사용
-- 작성자는 {skill}을(를) 사용했다.
0.961  Docker <- Docker를 공부 중이다
0.902  Redis <- Redis를 배울 예정이다
0.908  Kubernetes <- Kubernetes에 관심이 있다
-- 작성자는 {skill}을(를) 프로젝트에서 직접 사용한 경험이 있다.
0.001  Docker <- Docker를 공부 중이다
0.001  Redis <- Redis를 배울 예정이다
0.001  Kubernetes <- Kubernetes에 관심이 있다
== 전체 샘플 x 두 문구 비교 ==
0.974  0.003  Django <- Django 기반 쇼핑몰 API를 구현했다
0.001  0.005  Docker <- 배포 환경을 직접 구성했다
0.422  0.001  Redis <- 캐시 처리를 개선했다
0.892  0.001  Django <- Django, DRF, PostgreSQL 사용
0.004  0.001  Redis <- Redis는 사용해 보지 않았다
0.961  0.001  Docker <- Docker를 공부 중이다
0.001  0.002  PostgreSQL <- MySQL로 스키마를 설계했다
0.805  0.001  Spring <- Spring Boot로 REST API를 구현했다
0.811  0.006  Spring <- 스프링 프레임워크로 게시판을 개발했다
0.001  0.001  Redis <- Django, DRF, PostgreSQL 사용
0.961  0.001  Docker <- Docker를 공부 중이다
0.902  0.001  Redis <- Redis를 배울 예정이다
0.908  0.001  Kubernetes <- Kubernetes에 관심이 있다
== 중간 강도 문구 비교 ==
0.989 0.952 0.959  Django <- Django 기반 쇼핑몰 API를 구현했다
0.001 0.000 0.029  Docker <- 배포 환경을 직접 구성했다
0.017 0.362 0.004  Redis <- 캐시 처리를 개선했다
0.004 0.704 0.007  Django <- Django, DRF, PostgreSQL 사용
0.001 0.002 0.001  Redis <- Redis는 사용해 보지 않았다
0.047 0.033 0.001  Docker <- Docker를 공부 중이다
0.001 0.001 0.001  PostgreSQL <- MySQL로 스키마를 설계했다
0.942 0.766 0.020  Spring <- Spring Boot로 REST API를 구현했다
0.962 0.985 0.522  Spring <- 스프링 프레임워크로 게시판을 개발했다
0.000 0.001 0.031  Redis <- Django, DRF, PostgreSQL 사용
0.047 0.033 0.001  Docker <- Docker를 공부 중이다
0.014 0.010 0.004  Redis <- Redis를 배울 예정이다
0.007 0.015 0.006  Kubernetes <- Kubernetes에 관심이 있다
== 문구 2 추가 검증 ==
0.074  AWS <- AWS EC2에 Django 서버를 배포했다
0.961  PostgreSQL <- PostgreSQL로 테이블을 설계했다
0.804  Pandas <- Pandas로 데이터를 전처리했다
0.802  Git <- Git으로 팀원과 협업했다
0.749  FastAPI <- 외부 API를 FastAPI로 연동했다
0.046  Docker <- Docker 자격증을 준비하고 있다
0.004  Redis <- Redis 도입을 검토했으나 적용하지 않았다
0.001  Kubernetes <- Kubernetes 강의를 수강했다
0.217  React <- React 경험이 있는 팀원과 협업했다
```

## Vercel 배포 측정 (2026-12-23)

코드는 `feat/nli-deploy-check` 브랜치, Preview 배포에서 측정했다. 구성: Hobby, iad1, Python 3.12, torch 2.14.1+cpu, transformers 5.20.2, `VERCEL_SUPPORT_LARGE_FUNCTIONS=1`, `HF_HOME=/tmp/hf`. 입력은 고정한 샘플 문장 1개, 요청 4회.

| 항목 | 결과 |
|---|---|
| 함수 크기 (Vercel 화면 표시) | 399MB (압축 전후 중 어느 값인지 확인 안 됨, 모델 가중치 443MB는 실행 중 내려받음) |
| 빌드와 배포 시간 | 8분 42초 |
| 첫 요청 (cold) | 총 8.6초, 모델 로딩 7.53초, 추론 140ms |
| 이후 요청 3회 | 총 0.4~0.5초, 추론 217~315ms |
| 최대 메모리 | 741~874MB (한도 2GB) |
| 점수 | 0.952 (로컬 실험과 같음) |

확인 안 됨: Large Functions 설정 없이도 올라가는지, 여러 문장을 판정할 때의 응답 시간과 메모리, 오래 쉰 뒤의 콜드 스타트 시간.
