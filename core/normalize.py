# core/normalize.py
"""기술명의 표기를 통일한다 (docs/SPEC.md 3절 "기술 별칭 사전")."""

ALIASES = {
    "Spring": ["Spring Boot", "SpringBoot", "Spring Framework", "스프링", "스프링부트", "Boot"],
    "전자정부프레임워크": [
        "전자정부프레임웍", "전자정부 프레임워크", "eGovFrame", "eGovFramework", "전자정부프레임워크(eGovFrame)",
    ],
    "Java": ["자바"],
    "JavaScript": ["JS", "자바스크립트"],
    "TypeScript": ["TS", "타입스크립트"],
    "Python": ["파이썬"],
    "Django": ["장고"],
    "React": ["React.js", "ReactJS", "리액트"],
    "Vue": ["Vue.js", "VueJS"],
    "Node.js": ["Node", "NodeJS"],
    "MySQL": ["My SQL"],
    "PostgreSQL": ["Postgres"],
    "AWS": ["Amazon Web Services", "AWS EC2", "EC2", "AWS S3", "S3", "AWS RDS", "RDS", "AWS Lightsail", "Lightsail"],
    "Docker": ["도커"],
    "Kubernetes": ["k8s", "쿠버네티스"],
    "Git": ["깃"],
}

_LOOKUP = {
    alias.casefold(): canonical
    for canonical, aliases in ALIASES.items()
    for alias in [canonical, *aliases]
}


def normalize_name(name: str) -> str:
    """대소문자와 앞뒤 공백은 무시한다. 사전에 없는 이름은 그대로 둔다."""
    return _LOOKUP.get(name.strip().casefold(), name)


def name_key(name: str) -> str:
    """같은 기술인지 비교하는 키. 사전에 없는 이름도 대소문자를 무시한다."""
    return normalize_name(name).strip().casefold()


def normalize_skills(skills: list[dict]) -> list[dict]:
    return [{**skill, "name": normalize_name(skill["name"])} for skill in skills]
