# -*- coding: utf-8 -*-
"""쿠팡 파트너스 간편 링크 매핑.

준비물 이름 → 쿠팡 파트너스 단축 링크(lptag=AF5977696).
build.py 는 이 표에 있는 품목은 단축 링크를, 없는 품목은 일반 검색 URL 을 쓴다.
새 단축 링크가 생기면 아래 LINKS 에 한 줄만 추가하면 40편 전체에 반영된다.

2026-12-11 사용자가 발급한 단축 링크. 모두 q=<품목명>·lptag=AF5977696 로
해석되는 것을 확인했다(리다이렉트 페이로드의 rUrl 디코드).
- TOP10 핵심 준비물 10개(44개 버튼)
- 전문·특수 품목 10개(각 1개 버튼). 스테인리스 전용 클리너는 같은 q 로 두 개가
  와서 jokuP4hzwG 하나만 쓴다(jokwX7ae5s 는 동일 품목 중복).
"""

AFFILIATE_ID = "AF5977696"

LINKS = {
    "과탄산소다": "https://link.coupang.com/a/jojKd9tJiS",
    "키친타월": "https://link.coupang.com/a/jojSfX2RLE",
    "베이킹소다": "https://link.coupang.com/a/jojTuPOyzc",
    "주방세제": "https://link.coupang.com/a/jojVnH2OEC",
    "구연산": "https://link.coupang.com/a/joj9N6rVQG",
    "미세 분무기": "https://link.coupang.com/a/joj1dB7AbI",
    "부드러운 스펀지": "https://link.coupang.com/a/joj2sr0blI",
    "틈새 청소솔": "https://link.coupang.com/a/joj30XNT8S",
    "극세사 타월": "https://link.coupang.com/a/joka7Qns1k",
    "식초": "https://link.coupang.com/a/joj6vTnJN6",
    # ── 전문·특수 품목 (2026-12-11 추가) ──
    "전동 보풀제거기": "https://link.coupang.com/a/joklNRWcGO",
    "스팀다리미": "https://link.coupang.com/a/joknY9xwNE",
    "스웨이드 지우개(크레이프 고무)": "https://link.coupang.com/a/joko8Cy2LY",
    "김서림 방지 티슈": "https://link.coupang.com/a/jokric6xau",
    "결로 방지 흡수 테이프": "https://link.coupang.com/a/joksqrFyLs",
    "배수구 발포 클리너": "https://link.coupang.com/a/joktGZbt00",
    "스테인리스 전용 클리너": "https://link.coupang.com/a/jokuP4hzwG",
    "물때 방지 코팅제": "https://link.coupang.com/a/jokycHqT5U",
    "운동화 전용 지우개": "https://link.coupang.com/a/jokzh6ju1I",
    "울 건조 볼": "https://link.coupang.com/a/jokAgnsoSG",
    # ── 유사·변형 품목 확장 (2026-12-11) ──
    "도톰한 키친타월": "https://link.coupang.com/a/jojSfX2RLE",
    "극세사 행주": "https://link.coupang.com/a/joka7Qns1k",
    "극세사 천": "https://link.coupang.com/a/joka7Qns1k",
    "극세사 글라스 타월": "https://link.coupang.com/a/joka7Qns1k",
    "극세사 유리 타월": "https://link.coupang.com/a/joka7Qns1k",
    "분무기": "https://link.coupang.com/a/joj1dB7AbI",
    "셀룰로오스 스펀지": "https://link.coupang.com/a/joj2sr0blI",
    "식용 구연산": "https://link.coupang.com/a/joj9N6rVQG",
    "레몬(또는 구연산)": "https://link.coupang.com/a/joj9N6rVQG",
    "식초(또는 구연산)": "https://link.coupang.com/a/joj6vTnJN6",
    "중성 주방세제": "https://link.coupang.com/a/jojVnH2OEC",
    "실리콘 틈새 브러시": "https://link.coupang.com/a/joj30XNT8S",
    "수전 발수 코팅제": "https://link.coupang.com/a/jokycHqT5U",
    # ── 041화 세면대 막힘 품목 (2026-12-14 추가) ──
    "굵은 빨대(버블티 빨대)": "https://link.coupang.com/a/jtyyakQEvI",
    "버블티 빨대": "https://link.coupang.com/a/jtyyakQEvI",
    "굵은 빨대": "https://link.coupang.com/a/jtyyakQEvI",
}

