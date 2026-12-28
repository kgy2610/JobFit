# core/test_masking.py
from django.test import SimpleTestCase

from core.masking import mask

# 아래 정보는 모두 지어낸 것이다.


class MaskTests(SimpleTestCase):
    def check(self, text, expected, name="홍길동"):
        with self.subTest(text=text):
            self.assertEqual(mask(text, name), expected)

    def test_email(self):
        self.check("메일: gil.dong+job@example.co.kr 입니다", "메일: [이메일] 입니다")
        self.check("연락처abc@example.com", "연락처[이메일]")

    def test_phone(self):
        for number in (
            "010-1234-5678", "010.1234.5678", "010 1234 5678", "01012345678", "011-123-4567",
            "02-123-4567", "031) 123-4567", "(02) 1234-5678", "070-1234-5678",
            "+82 10-1234-5678", "+82-2-123-4567",
        ):
            self.check(f"전화 {number} 끝", "전화 [전화번호] 끝")

    def test_resident_number(self):
        self.check("900101-1234567", "[주민번호]")

    def test_address(self):
        for address in (
            "서울특별시 강남구 테헤란로 123",
            "서울시 테헤란로 123",
            "경기도 성남시 분당구 판교역로 235, 101동 1002호",
            "부산 해운대구 우동 123-4",
            "강원특별자치도 춘천시 중앙로 1 (중앙동)",
            "마포구 월드컵북로 5길 12",
            "경기 양평군 양서면 양수리 12번지",
        ):
            self.check(f"주소: {address}", "주소: [주소]")

    def test_name(self):
        self.check("홍길동 / 홍 길 동", "[이름] / [이름]")
        self.check("GILDONG Hong", "[이름]", name="Gildong Hong")

    def test_link(self):
        for link in (
            "https://www.notion.so/abc123?pvs=4", "http://localhost:8000/x", "www.example.com",
            "github.com/someone", "someone.github.io", "velog.io/@someone", "linkedin.com/in/someone",
            "myname.dev/portfolio",
        ):
            self.check(f"링크 {link} 끝", "링크 [링크] 끝")
        self.check("(github.com/someone)에서", "([링크])에서")
        self.check("저장소는 github.com.", "저장소는 [링크].")

    def test_keeps_technology_names_with_dots(self):
        for text in ("Node.js, Vue.js, ASP.NET 사용", "Socket.IO/WebSocket 구현", "Django/DRF"):
            self.check(text, text)

    def test_keeps_ordinary_portfolio_text(self):
        for text in (
            "2023.03 - 2024.02 쇼핑몰 프로젝트",
            "2024-01-15 배포, Django 5.2.20, Python 3.12",
            "응답 시간을 1200ms에서 300ms로 줄였습니다",
            "협업 도구 자동 3건 생성, 사용자 1,000명",
            "연구 결과로 3배 개선",
            "서울 소재 팀에서 REST API를 구현했습니다",
        ):
            self.check(text, text)
