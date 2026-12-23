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
    # ── 우선순위 품목 7종 (2026-12-14 추가) ──
    # 코멧 홈 메쉬 사각 세탁망 3종 세트 (4523384108)
    "세탁망": "https://link.coupang.com/a/jtyGYgR92W",
    # 인글로우 스테인리스 계량 스푼 5종 세트 (8705839203)
    "계량스푼": "https://link.coupang.com/a/jtyIZMHeZE",
    # 프로그 고운 아가베 천연펄프 수세미 6개입 (6185521778)
    "부드러운 수세미": "https://link.coupang.com/a/jtAnK2ABEa",
    # 플레이왁스 스티커 리무버 타르 제거제 500ml (7551867093)
    "스티커 제거제 스프레이": "https://link.coupang.com/a/jtAq75JMv6",
    # 그린 소독용 에탄올 1L (178970876) — 스프레이·알코올 두 키명에 함께 연결
    "소독용 에탄올 스프레이": "https://link.coupang.com/a/jtAtuhrmSa",
    "소독용 알코올(에탄올)": "https://link.coupang.com/a/jtAtuhrmSa",
    # Core All Kitchen 메쉬 빨래 니트 건조대 2단 (9726267059) — 니트 평건조·건조대
    "평건조 망": "https://link.coupang.com/a/jtAwdnoDu0",
    "건조대": "https://link.coupang.com/a/jtAwdnoDu0",
    # 힘좋은 세탁볼 1+1 패딩세탁볼 런드리볼 (9783075406) — 패딩 솜 풀기 단계
    "빈 페트병 2개": "https://link.coupang.com/a/jtAyx60voO",
    # 월드크린 빨대솔 10종 세트 (8308520796) — 틈새·병 안쪽 세척솔
    "실리콘 병솔": "https://link.coupang.com/a/jtAEggrgbs",
    "마른 칫솔": "https://link.coupang.com/a/jtAEggrgbs",
    # CLEVENA 지퍼 윤활제 그리스 (9827990010) — 무색 양초 대용 윤활제
    "무색 양초": "https://link.coupang.com/a/jtAGI5Y9YW",
    # ── 18종 단축 링크 (2026-12-17 추가, 사용자 발급 순서 1~18) ──
    # 1. 욕실용 스퀴지 (047·017) — 017화는 "욕실 스퀴지" 키명
    "욕실용 스퀴지": "https://link.coupang.com/a/jxLfrGhS9I",
    "욕실 스퀴지": "https://link.coupang.com/a/jxLfrGhS9I",
    # 2. 클렌징 오일 (048·028) — 028화는 "대용량 클렌징 오일" 키명
    "클렌징 오일": "https://link.coupang.com/a/jxLino91Eq",
    "대용량 클렌징 오일": "https://link.coupang.com/a/jxLino91Eq",
    # 3. 미니 지퍼백 (048·010) — 010화는 "지퍼백" 키명
    "미니 지퍼백": "https://link.coupang.com/a/jxLkGev2w8",
    "지퍼백": "https://link.coupang.com/a/jxLkGev2w8",
    # 4. 리필용 쿠션 퍼프 (048)
    "리필용 쿠션 퍼프": "https://link.coupang.com/a/jxLo9KlznU",
    # 5. 규조토 티코스터 (049)
    "규조토 티코스터": "https://link.coupang.com/a/jxLtxmLslw",
    # 6. 우드 케어 오일 (049)
    "우드 케어 오일": "https://link.coupang.com/a/jxLvDv2izs",
    # 7. 초극세사 클리닝 천 (050)
    "초극세사 클리닝 천": "https://link.coupang.com/a/jxLD7m49BI",
    # 8. 무알코올 모니터 클리너 (050)
    "무알코올 모니터 클리너": "https://link.coupang.com/a/jxLHQ5fzc4",
    # 9. 스테인리스 비누 (045)
    "스테인리스 비누": "https://link.coupang.com/a/jxLKhtwUYn",
    # 10. 실리콘 변기솔 (021)
    "실리콘 변기솔": "https://link.coupang.com/a/jxLOwOXZZI",
    # 11. 플라스틱 스크래퍼 (016·024)
    "플라스틱 스크래퍼": "https://link.coupang.com/a/jxLRN7M9Ui",
    # 12. 스웨이드 브러시 (029)
    "스웨이드 브러시": "https://link.coupang.com/a/jxL9AqD6VE",
    # 13. 발수 스프레이 (029)
    "발수 스프레이": "https://link.coupang.com/a/jxMbyaXdjo",
    # 14. 김치통 세척 브러시 (026)
    "김치통 세척 브러시": "https://link.coupang.com/a/jxMenVIFMq",
    # 15. 초극세사 면봉 (030)
    "초극세사 면봉": "https://link.coupang.com/a/jxMgDzopGe",
    # 16. 가습기 전용 세정제 (030)
    "가습기 전용 세정제": "https://link.coupang.com/a/jxMiQJewKG",
    # 17. 창문 단열 에어캡 (034) — 기존 "결로 방지 흡수 테이프"(joksqrFyLs)와는 다른 품목
    "창문 단열 에어캡": "https://link.coupang.com/a/jxMlbNMt9o",
    "결로 방지 에어캡": "https://link.coupang.com/a/jxMlbNMt9o",
    # 18. 정전기 방지 스프레이 (033) — 033화 준비물 키명은 "휴대용 미스트"
    "휴대용 미스트": "https://link.coupang.com/a/jxMnLKsGnk",
    "정전기 방지 스프레이": "https://link.coupang.com/a/jxMnLKsGnk",
    # ── 055·056화 변형 키명 (2026-12-19 추가) ──
    # 055화 5번째 준비물 "마른 키친타월·수건" → 키친타월 단축 링크
    "마른 키친타월·수건": "https://link.coupang.com/a/jojSfX2RLE",
    # 056화 "소독용 에탄올(70%)" → 소독용 에탄올 단축 링크(jtAtuhrmSa)
    "소독용 에탄올(70%)": "https://link.coupang.com/a/jtAtuhrmSa",
    "소독용 에탄올": "https://link.coupang.com/a/jtAtuhrmSa",
    # ── 8종 단축 링크 (2026-12-20 추가, 사용자 발급 순서 1~8) ──
    # 1. 패브릭 소파 클리너 (055화) — 버블싹 패브릭소파 클리너 500ml (상품 4791947716)
    "패브릭 소파 클리너": "https://link.coupang.com/a/jDxhV9kG8y",
    # 2. 방수 매트리스 커버 (055화) — 국내생산 방수매트리스커버 지퍼형 6면 (상품 8507522185)
    "방수 매트리스 커버": "https://link.coupang.com/a/jDxl9TLpE4",
    # 3. 밀폐 양념통 (053화) — 위티미티 원터치 실리콘 밀폐 양념통 세트 (상품 9312331251)
    "밀폐 양념통": "https://link.coupang.com/a/jDxsXHWfRs",
    # 4. jDxvx5LloO (상품 44612404 · itemId 160028214)는 봇 차단으로 상품명 미확인 — 매핑 보류
    # 5. 은 세척 천 (052화) — 솔앤솔 올인원 금·은 퍼펙트 클리너 + 핀셋 + 폴리싱천 세트 (상품 8178947496)
    "은 세척 천": "https://link.coupang.com/a/jDxBhc0iXI",
    # 6. 스테인리스 수저 세트 — 윌리브 국산 304스텐 수저세트 (상품 7143428240).
    #    054화 키가 "스테인리스 냄비·수저 세트"로 묶여 있어, 수저 링크는 045화 "스테인리스 숟가락"과 수저 변형 키에 연결
    "스테인리스 숟가락": "https://link.coupang.com/a/jDxIVLW9vg",
    "스테인리스 수저 세트": "https://link.coupang.com/a/jDxIVLW9vg",
    "스테인리스 수저": "https://link.coupang.com/a/jDxIVLW9vg",
    # 7. 화이트보드 마카 (051화) — 모나미 보드마카 흑·청·적 4p+2p+2p 세트 (상품 9673102145)
    "화이트보드 마카": "https://link.coupang.com/a/jDxRruHKq4",
    # 8. 스테인리스 냄비 (054화) — 키친아트 인덕션 올가 스텐냄비 3종세트 (상품 214022280).
    #    054화 처방의 주 대상이 냄비라 "스테인리스 냄비·수저 세트" 버튼에 연결
    "스테인리스 냄비·수저 세트": "https://link.coupang.com/a/jDxNMW1cvk",
    "스테인리스 냄비": "https://link.coupang.com/a/jDxNMW1cvk",
    # ── 추가 6종 단축 링크 (2026-12-20 추가, 사용자 발급 순서 9~14) ──
    # 9. 청소용 블루택 (056화) + 블루택(점착 클레이) (036화) — 보스틱 블루택 점토점착제 90G 블루 (상품 7000787435)
    "청소용 블루택": "https://link.coupang.com/a/jDxVzRe2km",
    "블루택(점착 클레이)": "https://link.coupang.com/a/jDxVzRe2km",
    # 10. 섬유유연제 (040화) + 섬유유연제(린스) (022화) + 섬유유연제·린스 (033화)
    #     — 피지 모락셀라 실내건조 섬유유연제 뽀송한 코튼향 2L (상품 9531514933)
    "섬유유연제": "https://link.coupang.com/a/jDxX5RqLgO",
    "섬유유연제(린스)": "https://link.coupang.com/a/jDxX5RqLgO",
    "섬유유연제·린스": "https://link.coupang.com/a/jDxX5RqLgO",
    # 11. 주방 고무장갑 (040·058화) + 고무장갑 (041화) — 리스코 튼튼탄탄 니트릴 고무장갑 질긴 고리형 (상품 9794561894)
    "주방 고무장갑": "https://link.coupang.com/a/jDx0IxQ5hk",
    "고무장갑": "https://link.coupang.com/a/jDx0IxQ5hk",
    # 12. 순면 화장솜 (028화) + 화장솜 (027화) — 코리아나 앰플엔 3겹 순면 100% 화장솜 80매 (상품 7658434825)
    "순면 화장솜": "https://link.coupang.com/a/jDx2MmUZJQ",
    "화장솜": "https://link.coupang.com/a/jDx2MmUZJQ",
    # 13. 식용유 (054화) + 식용유·글리세린 (032화) — 해표 콩기름 식용유 1.8L 2개 (상품 487322)
    "식용유": "https://link.coupang.com/a/jDx4HeI9Nl",
    "식용유·글리세린": "https://link.coupang.com/a/jDx4HeI9Nl",
    # 14. 마른 목욕 수건 (031·039화) + 흰 수건 (042화) + 마른 수건 (057화)
    #     — 천마물산 국산 업소용수건 미용실수건 엠보수건 95g 34*77cm 10장 (상품 7430829269, 카키 10개 옵션)
    "마른 목욕 수건": "https://link.coupang.com/a/jDx74Qkg7o",
    "흰 수건": "https://link.coupang.com/a/jDx74Qkg7o",
    "마른 수건": "https://link.coupang.com/a/jDx74Qkg7o",
    # ── 추가 10종 단축 링크 (2026-12-20 저녁 추가, 사용자 발급 순서 1~10) ──
    # 1. 울 전용 중성세제 (031화) — 테크 울드라이 오리지널 중성세제 리필 1.3L (상품 2962137 · item 3613382)
    "울 전용 중성세제": "https://link.coupang.com/a/jDyb38e9Ho",
    # 2. 헤어 컨디셔너(대용량) (031화) — 팬틴 극손상케어 컨디셔너 1.8L (상품 8085379688 · item 22815250540)
    "헤어 컨디셔너(대용량)": "https://link.coupang.com/a/jDyiOHCGAe",
    # 3. 옷솔 (040화) — 풀라스 강력 니트 세탁소 충전식 업소용 옷 보풀제거기 (상품 7712096941 · item 20675619132).
    #    후보 목록의 "전동 옷솔/옷솔(040)" 자리라 040화 옷솔 키에 연결한다(22화 "전동 보풀제거기"는 기존 링크 유지)
    "옷솔": "https://link.coupang.com/a/jDykXPMhYi",
    "전동 옷솔": "https://link.coupang.com/a/jDykXPMhYi",
    # 4. 휴대용 얼룩 티슈 (028화) + 휴대용 얼룩 제거 티슈 (057화)
    #    — 1초클린 이베야 휴대용 얼룩제거 의류 신발 클린징 티슈 20매 (상품 8553258259 · item 29029110232)
    "휴대용 얼룩 티슈": "https://link.coupang.com/a/jDyo2gUHpQ",
    "휴대용 얼룩 제거 티슈": "https://link.coupang.com/a/jDyo2gUHpQ",
    # 5. 세탁 브러시 (009화) — 오엔리빙 운동화솔 신발 세탁솔 화장실 청소솔 브러쉬 2종 세트 (상품 8832173686 · item 25735273526)
    "세탁 브러시": "https://link.coupang.com/a/jDysaLlxHU",
    # 6. 넓은 어깨 옷걸이 (035화) — 코멧 와이드 어깨 뿔 방지 자켓용 옷걸이 30개 (상품 9050676618 · item 26563311866)
    "넓은 어깨 옷걸이": "https://link.coupang.com/a/jDywonEuDk",
    # 7. 세탁 대야 (025화) — 코멧 홈 접이식 다용도 대야 L 사이즈 (상품 6617512821 · item 15031592587)
    "세탁 대야": "https://link.coupang.com/a/jDyyo2L1FY",
    # 8. 다리미판 (046화) — 엠리빙 프리미엄 헤이즐 스탠드 다리미판 (상품 8799507092 · item 25620699845)
    "다리미판": "https://link.coupang.com/a/jDyAgS2uqa",
    # 9. 헤어드라이어 (035화) — 유닉스 1700W 접이식 헤어 드라이어 UN-A1690 (상품 237746555 · item 753265132)
    "헤어드라이어": "https://link.coupang.com/a/jDyJhdSHlI",
    # 10. 금속 옷핀 (033화) — 빅사이즈 대형 옷핀 특대형 8.5cm 10개 실버 (상품 9785895849 · item 29298878366)
    "금속 옷핀": "https://link.coupang.com/a/jDziHsB3sG",
    # ── 062화 변형 키명 (2026-12-22 추가) ──
    # 062화 "실리콘 스크래퍼" → 플라스틱 스크래퍼 단축 링크(jxLRN7M9Ui, 리보리아 멀티 스크래퍼 PP)로 연결.
    # 금속이 아닌 스크래퍼라 계란 뭉친 것을 바닥에 긁지 않고 떠내는 용도는 같지만, 재질은 실리콘이 아닌 PP입니다.
    # 전용 실리콘 스크래퍼 단축 링크가 발급되면 이 키를 새 링크로 바꿔 주세요.
    "실리콘 스크래퍼": "https://link.coupang.com/a/jxLRN7M9Ui",
    # ── 064화 변형 키명 (2026-12-23 추가) ──
    # 064화 "두꺼운 고무장갑" → 주방 고무장갑 단축 링크(jDx0IxQ5hk, 리스코 튼튼탄탄 니트릴 고무장갑)로 연결
    "두꺼운 고무장갑": "https://link.coupang.com/a/jDx0IxQ5hk",
    # 064화 "일회용 키친타월" → 키친타월 단축 링크(jojSfX2RLE)로 연결
    "일회용 키친타월": "https://link.coupang.com/a/jojSfX2RLE",
}

