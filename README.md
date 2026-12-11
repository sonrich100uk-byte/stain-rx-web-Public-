# 1초 얼룩·살림 처방기

유튜브 쇼츠 채널 **1분 살림치트키**에서 실제로 제작·검수한 살림 처방을 검색용 정적 페이지로 다시 정리한 사이트입니다.

- 서버·빌드가 필요 없는 **순수 정적 HTML/CSS** (JavaScript는 메인 페이지의 검색·필터만)
- 메인 1장 + 처방 페이지 **40장** (001~040화), 총 41개 주소
- 실패한 방법 → 원인 → 정확한 순서와 비율 → 소재별 금지사항 → 준비물 → FAQ 순서
- 모바일 우선, 다크 모드 대응, 검색엔진용 JSON-LD(HowTo · FAQPage · BreadcrumbList) 포함

## 폴더 구조

```
index.html                  메인 (검색 + 공간/상황 필터 + 카드 40장)
recipes/*.html              회차별 처방 페이지
assets/style.css            공통 디자인
assets/favicon.svg
assets/img/*.jpg            카드·본문 이미지 (720×1280)
assets/og/*.jpg             공유 카드 이미지 (1200×630)
sitemap.xml                 주소 41개
robots.txt
set_domain.py               배포 주소 일괄 변경 도우미
DEPLOY_GUIDE.md             배포·검색등록·제휴 링크 안내
```

## 배포 (Cloudflare Workers)

- 운영 주소: **https://stain-rx-web.sonrich100uk.workers.dev**
- Cloudflare Workers 프로젝트 `stain-rx-web` 이 이 저장소와 연결되어 있어, `main` 브랜치에 푸시하면 자동으로 다시 배포됩니다.
- 빌드 설정: Build command **비움**, Deploy command **`npx wrangler deploy --assets=.`** (정적 파일은 저장소 루트를 그대로 올립니다 — `wrangler.jsonc`)

정식 주소(canonical)는 `https://stain-rx-web.sonrich100uk.workers.dev` 로 들어 있습니다.
배포 주소가 다르다면 아래 한 줄로 전체 주소를 바꾸세요.

```
python3 set_domain.py https://내주소.workers.dev
```

자세한 절차(검색엔진 등록, 쿠팡파트너스 링크 교체)는 [DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)에 있습니다.

## 회차

| 회차 | 주제 | 페이지 |
|---|---|---|
| 001~028 | 난방비·싱크대·욕실 곰팡이·김치통·볼펜·패딩 등 | `recipes/` |
| 029 | 스웨이드·어그부츠 하얗게 뜬 물얼룩 | [suede-water-stain](recipes/suede-water-stain.html) |
| 030 | 초음파 가습기 분홍 물때·진동자 | [humidifier-pink-biofilm](recipes/humidifier-pink-biofilm.html) |
| 031 | 줄어든 울 니트·아이옷이 된 니트 | [wool-knit-shrink](recipes/wool-knit-shrink.html) |
| 032 | 냉동실 서랍에 두껍게 낀 성에 | [freezer-frost](recipes/freezer-frost.html) |
| 033 | 겨울 치마·니트에 붙는 정전기 | [winter-static-electricity](recipes/winter-static-electricity.html) |
| 034 | 겨울 창문 결로 물방울·창틀 곰팡이 | [window-condensation](recipes/window-condensation.html) |
| 035 | 세탁 후 납작하게 뭉친 패딩 솜 | [padding-fluff-restore](recipes/padding-fluff-restore.html) |
| 036 | 스마트폰 충전 단자에 뭉친 먼지 | [charging-port-dust](recipes/charging-port-dust.html) |
| 037 | 패딩·가방 지퍼가 뻑뻑할 때 | [zipper-stuck](recipes/zipper-stuck.html) |
| 038 | 겨울 안경 김서림·렌즈 유분막 | [glasses-fog](recipes/glasses-fog.html) |
| 039 | 늘어난 티셔츠·맨투맨 목 시보리 | [tshirt-collar-stretch](recipes/tshirt-collar-stretch.html) |
| 040 | 검은 코트에 붙은 먼지·반려동물 털 | [black-coat-lint](recipes/black-coat-lint.html) |

## 안내

- 세제·산·염소계 제품은 반드시 라벨의 주의사항을 따르고, 처음 쓰는 소재는 눈에 보이지 않는 곳에 먼저 테스트하세요.
- 이 사이트는 쿠팡파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다. `최저가 보기` 링크는 상품 검색 주소이며 가격·재고는 판매처 기준입니다.
- 내용은 채널 영상에서 확인한 사실을 바탕으로 정리했으며, 소재·제품 상태에 따라 결과가 달라질 수 있습니다.
