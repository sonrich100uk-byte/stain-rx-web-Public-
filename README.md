# 1초 얼룩·살림 처방기

유튜브 쇼츠 채널 **1분 살림치트키**에서 실제로 제작·검수한 살림 처방을 검색용 정적 페이지로 다시 정리한 사이트입니다.

- 서버·빌드가 필요 없는 **순수 정적 HTML/CSS** (JavaScript는 메인 페이지의 검색·필터만)
- 메인 1장 + 처방 페이지 **37장**, 총 38개 주소
- 실패한 방법 → 원인 → 정확한 순서와 비율 → 소재별 금지사항 → 준비물 → FAQ 순서
- 모바일 우선, 다크 모드 대응, 검색엔진용 JSON-LD(HowTo · FAQPage · BreadcrumbList) 포함
- 이미지는 모두 **2D 생활툰** 스타일. 2026-12-12에 실사 스타일로 만들어진 001~007화 7편은 사이트에서 빼고 `_build/data_retired_silhouette.py`에 보관했습니다(내용은 그대로 살아 있습니다).

## 폴더 구조

```
index.html                  메인 (검색 + 공간/상황 필터 + 카드 37장)
recipes/*.html              처방 페이지
assets/style.css            공통 디자인
assets/favicon.svg
assets/img/*.jpg            카드·본문 이미지 (720×1280)
assets/og/*.jpg             공유 카드 이미지 (1200×630)
sitemap.xml                 주소 38개
robots.txt
_redirects                  정리한 옛 주소 → 메인 301
set_domain.py               배포 주소 일괄 변경 도우미
DEPLOY_GUIDE.md             배포·검색등록·제휴 링크 안내
```

## 배포 (Cloudflare Workers)

- 운영 주소: **https://stain-rx-web.1min-salim-kr.workers.dev**
- Cloudflare Workers 프로젝트 `stain-rx-web` 이 이 저장소와 연결되어 있어, `main` 브랜치에 푸시하면 자동으로 다시 배포됩니다.
- 빌드 설정: Build command **비움**, Deploy command **`npx wrangler deploy --assets=.`** (정적 파일은 저장소 루트를 그대로 올립니다 — `wrangler.jsonc`)

정식 주소(canonical)는 `https://stain-rx-web.1min-salim-kr.workers.dev` 로 들어 있습니다.
배포 주소가 다르면 아래 한 줄로 전체 주소를 바꾸세요.

```
python3 set_domain.py https://내주소.workers.dev
```

자세한 절차(검색엔진 등록, 쿠팡파트너스 링크 교체)는 [DEPLOY_GUIDE.md](DEPLOY_GUIDE.md)에 있습니다.

## 처방 목록

| 주제 | 페이지 |
|---|---|
| 탄 스테인리스 냄비 바닥 | [burnt-pot](recipes/burnt-pot.html) |
| 흰 셔츠 땀얼룩 | [shirt-sweat-stain](recipes/shirt-sweat-stain.html) |
| 샤워기 헤드 물때 | [showerhead-limescale](recipes/showerhead-limescale.html) |
| 도마 김치 물듦·비린내 | [cutting-board](recipes/cutting-board.html) |
| 스텐 텀블러 커피때 | [tumbler-coffee](recipes/tumbler-coffee.html) |
| 뿌연 유리컵 물때 | [glass-cup](recipes/glass-cup.html) |
| 코팅 프라이팬 기름때 | [frying-pan](recipes/frying-pan.html) |
| 전자레인지 기름때 | [microwave-grease](recipes/microwave-grease.html) |
| 인덕션 탄 자국 | [induction-burn](recipes/induction-burn.html) |
| 화장실 타일 줄눈 | [tile-grout](recipes/tile-grout.html) |
| 전기포트 석회 물때 | [kettle-limescale](recipes/kettle-limescale.html) |
| 세탁기 세제투입구 | [detergent-drawer](recipes/detergent-drawer.html) |
| 욕실 수전 물때 | [faucet-limescale](recipes/faucet-limescale.html) |
| 변기 요석 | [toilet-scale](recipes/toilet-scale.html) |
| 니트 보풀 | [knit-pilling](recipes/knit-pilling.html) |
| 레인지후드 필터 | [hood-filter](recipes/hood-filter.html) |
| 스티커 자국 | [sticker-residue](recipes/sticker-residue.html) |
| 베개 피지 때 | [pillow-yellow-stain](recipes/pillow-yellow-stain.html) |
| 김치통 양념 배임 | [kimchi-container-stain](recipes/kimchi-container-stain.html) |
| 볼펜 자국 | [ballpoint-ink](recipes/ballpoint-ink.html) |
| 패딩 카라 화장품 자국 | [padding-collar-cosmetics](recipes/padding-collar-cosmetics.html) |
| 스웨이드·어그부츠 물얼룩 | [suede-water-stain](recipes/suede-water-stain.html) |
| 가습기 분홍 물때 | [humidifier-pink-biofilm](recipes/humidifier-pink-biofilm.html) |
| 줄어든 울 니트 | [wool-knit-shrink](recipes/wool-knit-shrink.html) |
| 냉동실 성에 | [freezer-frost](recipes/freezer-frost.html) |
| 겨울 정전기 | [winter-static-electricity](recipes/winter-static-electricity.html) |
| 창문 결로·창틀 곰팡이 | [window-condensation](recipes/window-condensation.html) |
| 패딩 솜 복원 | [padding-fluff-restore](recipes/padding-fluff-restore.html) |
| 충전 단자 먼지 | [charging-port-dust](recipes/charging-port-dust.html) |
| 지퍼 뻑뻑 | [zipper-stuck](recipes/zipper-stuck.html) |
| 안경 김서림 | [glasses-fog](recipes/glasses-fog.html) |
| 늘어난 티셔츠 목 | [tshirt-collar-stretch](recipes/tshirt-collar-stretch.html) |
| 검은 코트 먼지·털 | [black-coat-lint](recipes/black-coat-lint.html) |
| 막힌 세면대·머리카락 | [sink-drain-clog](recipes/sink-drain-clog.html) |
| 옷 고기 기름얼룩 | [oil-stain-clothes](recipes/oil-stain-clothes.html) |
| 뻣뻣한 수건 흡수력 | [towel-absorb-restore](recipes/towel-absorb-restore.html) |
| 뚝배기 세제 거품 | [clay-pot-detergent](recipes/clay-pot-detergent.html) |

## 안내

- 세제·산·염소계 제품은 반드시 라벨의 주의사항을 따르고, 처음 쓰는 소재는 눈에 보이지 않는 곳에 먼저 테스트하세요.
- 이 사이트는 쿠팡파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받을 수 있습니다. `최저가 보기` 링크는 상품 검색 주소이며 가격·재고는 판매처 기준입니다.
- 내용은 채널 영상에서 확인한 사실을 바탕으로 정리했으며, 소재·제품 상태에 따라 결과가 달라질 수 있습니다.
