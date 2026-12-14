# 배포 안내서 — 1초 얼룩·살림 처방기

이 폴더는 **서버 없이 돌아가는 정적 웹사이트**입니다.
GitHub 저장소(`sonrich100uk-byte/stain-rx-web-Public-`)에 올라가 있고, **Cloudflare Workers** 에 연결되어 `main` 푸시만 하면 자동으로 다시 배포됩니다.

- 지금 주소(운영): **https://stain-rx-web.1min-salim-kr.workers.dev**
- 사이트 구성: 메인 1장 + 처방 페이지 39장 · sitemap 주소 40개
- 비용: Cloudflare Workers 무료 플랜 (정적 파일 요청·대역폭 무료)
- 준비물: Cloudflare 계정(무료) · GitHub 저장소 또는 이 폴더 / `stain_rx_web.zip`
- 정식 주소(canonical) 기본값: `https://stain-rx-web.1min-salim-kr.workers.dev`

---

## 방법 A. GitHub 연결 (현재 방식 — 한 번만 설정하면 이후 자동 갱신)

1. **https://dash.cloudflare.com** 접속 → 계정이 없으면 가입(이메일만 있으면 됩니다).
2. 왼쪽 메뉴 **Workers & Pages** → **Create** → **Workers** 탭 → **Import a repository** (Git 연결).
3. GitHub 계정을 연결하고 저장소 **`stain-rx-web-Public-`** 을 고른 뒤 프로젝트 이름을 **`stain-rx-web`** 으로 입력합니다.
4. 빌드 설정은 아래 두 칸만 확인합니다.

   | 항목 | 값 |
   |---|---|
   | Build command | **(비워 둠 — 빌드 없음)** |
   | Deploy command | **`npx wrangler deploy --assets=.`** |

   - 소스 폴더·정적 파일 설정은 저장소의 **`wrangler.jsonc`** 가 대신합니다(저장소 루트 `.` 의 HTML·CSS·이미지를 그대로 올림).
5. **Deploy** → 잠시 뒤 `https://stain-rx-web.<서브도메인>.workers.dev` 주소가 나옵니다.
   - 이 사이트는 workers.dev 서브도메인을 `1min-salim-kr` 로 바꿔 두어서 주소가 `https://stain-rx-web.1min-salim-kr.workers.dev` 이고, 파일에 들어 있는 정식 주소와 그대로 맞습니다.
   - 서브도메인은 Cloudflare **Workers & Pages → 계정 설정(Change)** 에서 바꿀 수 있습니다. 주소가 달라지면 아래 **3. 주소 바꾸기**를 하세요.
6. **Settings → Domains & Routes** 에서 `workers.dev` 주소(Production)가 **켜져 있어야** 공개됩니다. 꺼져 있으면 그 항목의 **Enable** 을 누릅니다.
7. 이후에는 GitHub `main` 브랜치에 푸시할 때마다 자동으로 다시 배포됩니다.

---

## 방법 B. 내 컴퓨터에서 바로 올리기 (wrangler)

1. Node.js를 설치하고, 이 폴더(저장소)에서 `npx wrangler login` → 브라우저에서 Cloudflare 계정 승인.
2. 같은 폴더에서 `npx wrangler deploy --assets=.` → 위와 같은 주소로 바로 배포됩니다.

> 폴더를 통째로 올리는 방식(Cloudflare Pages 의 Upload assets)도 쓸 수 있지만, 지금 운영 주소는 Workers(`stain-rx-web`)라서 주소가 달라집니다. 그때는 **3. 주소 바꾸기** 를 먼저 하세요.

---

## 3. 주소 바꾸기 (배포 주소가 다를 때)

파일 안의 정식 주소는 `https://stain-rx-web.1min-salim-kr.workers.dev` 로 들어 있습니다.
배포 주소가 다르면 검색엔진에 잘못된 정식 주소를 알리게 되므로, 아래 한 줄로 전체를 바꿉니다.

```
python3 set_domain.py https://내주소.workers.dev
```

→ `index.html`, `recipes/*.html`, `sitemap.xml`, `robots.txt` 가 한 번에 바뀝니다.
바뀐 파일을 커밋·푸시(또는 다시 업로드)하면 끝입니다.

> 파이썬이 없으면 GitHub에서 파일을 직접 열어 `https://stain-rx-web.1min-salim-kr.workers.dev` 를 새 주소로 바꿔도 됩니다(파일마다 한 번씩).

---

## 4. 쿠팡파트너스 링크 넣기 (선택)

지금 준비물 카드의 `최저가 보기` 버튼은 **쿠팡 검색 주소**로 연결되어 있어서, 링크를 넣기 전에도 눌러서 쓸 수 있습니다.
수익 링크로 바꾸려면 이렇게 하세요.

1. 쿠팡파트너스에 가입 → 홍보할 상품을 고르고 **짧은 링크(단축 URL)** 를 복사합니다.
2. `recipes` 폴더에서 해당 처방 파일을 엽니다. (예: `recipes/kimchi-container-stain.html`)
3. 파일 안에서 아래 부분을 찾습니다(주석으로 표시되어 있어요).

   ```html
   <!-- ▼ 쿠팡파트너스 단축 링크가 나오면 아래 href 값만 바꾸면 됩니다 ▼ -->
   <a class="buy" href="https://www.coupang.com/np/search?q=..." ...>최저가 보기</a>
   ```

4. `href="..."` 안의 주소만 복사한 단축 링크로 바꿉니다. **나머지(따옴표, class, rel 속성)는 그대로 두세요.**
5. 저장 → 커밋·푸시(또는 다시 업로드).

**알아두실 점**

- 공정위 문구(쿠팡파트너스 활동 고지)는 페이지 하단과 준비물 카드 아래에 **이미 들어 있습니다.** 지우지 마세요.
- `rel="nofollow sponsored"` 도 그대로 두세요. 유료 링크임을 검색엔진에 알리는 표시입니다.
- 한 페이지에 버튼이 3~4개 있습니다. **전부 채우지 않아도 됩니다.** 실제로 권할 수 있는 것만 넣는 편이 신뢰에 좋습니다.
- 링크를 넣기 전에 쿠팡파트너스 약관에서 "본인 구매 금지" 등 조건을 확인하세요.

---

## 5. 검색엔진에 등록하기 (구글·네이버)

배포만 하면 검색에는 잘 안 나옵니다. 아래 두 곳에 주소를 알려 주세요. (색인까지 보통 1~7일)

### 구글 서치 콘솔

1. https://search.google.com/search-console → **속성 추가** → **URL 접두어**에 `https://stain-rx-web.1min-salim-kr.workers.dev` 입력.
2. 소유 확인: **HTML 태그** 방식을 고르면 `<meta name="google-site-verification" ...>` 한 줄이 나옵니다.
   이 한 줄을 `index.html`의 `<head>` 안(예: `<meta name="theme-color"...>` 바로 아래)에 붙여 넣고 다시 배포 → **확인** 클릭.
3. 왼쪽 **Sitemaps** → `sitemap.xml` 입력 → **제출**.

### 네이버 서치어드바이저

1. https://searchadvisor.naver.com → **웹마스터 도구** → 사이트 등록에 `https://stain-rx-web.1min-salim-kr.workers.dev` 입력.
2. 소유 확인: **HTML 태그** 방식을 골라 나온 메타 태그를 `index.html`의 `<head>`에 붙여 넣고 다시 배포 → **소유 확인**.
3. **요청 → 사이트맵 제출**에서 `sitemap.xml` 제출, **robots.txt** 수집 요청도 한 번 눌러 주세요.

> `robots.txt`와 `sitemap.xml`은 이미 만들어져 있고, 주소만 3번 단계에서 바꾸면 됩니다.

---

## 6-1. 방문·클릭 자동 집계 켜기 (worker.js + KV)

이제 이 사이트는 **정적 파일 + `worker.js`(Cloudflare Workers)** 로 배포됩니다.
`worker.js` 는 `/api/*` 만 맡고, 나머지 요청은 지금처럼 정적 파일을 그대로 서빙합니다.

| 주소 | 하는 일 |
|---|---|
| `POST /api/track` | 처방 페이지의 방문·‘최저가 보기’ 클릭을 받아 하루치로 셉니다 (봇·프리페치는 제외) |
| `GET /api/stats?days=7` | 최근 1~14일 일별 방문·클릭·상위 회차·상위 품목 (기본 7일) |
| `GET /api/health` | KV 가 붙었는지, 오늘 숫자가 얼마인지 확인 |

> KV 가 아직 없어도 **사이트는 정상 동작**합니다. 그때는 `/api/track` 이 `{"ok":true,"stored":false,"reason":"no_kv"}` 로 조용히 답하고, `/api/stats` 는 `kv_connected:false` 를 돌려줍니다.

### KV 저장소 만드는 순서 (한 번만)

1. https://dash.cloudflare.com → 왼쪽 **Workers & Pages** → **KV** → **Create instance**(또는 Create namespace).
2. 이름: `STAIN_RX_STATS` (아무 이름이나 괜찮습니다) → 생성.
3. 목록에서 그 KV 를 눌러 **Namespace ID** 를 복사합니다.
4. 저장소의 `wrangler.jsonc` 에서 아래 두 줄의 `//` 주석을 풀고 `<KV_NAMESPACE_ID>` 자리에 붙여 넣습니다.

   ```jsonc
   "kv_namespaces": [
     { "binding": "STATS_KV", "id": "여기에-복사한-ID" }
   ]
   ```

5. 커밋·푸시(또는 `npx wrangler deploy --assets=.`) → 다시 배포됩니다.
6. `https://stain-rx-web.1min-salim-kr.workers.dev/api/health` 를 열어 `"kv_connected": true` 가 나오면 켜진 것입니다.
7. 이후 미니앱 **‘살림 웹툴 & 쿠파스 퍼널’** 이 7일치 숫자를 자동으로 읽어 갑니다(주문·수익만 직접 입력).

> 무료 플랜 KV 쓰기 한도는 하루 1,000회입니다. 방문·클릭이 그보다 많아지면 집계가 일부 빠질 수 있으니, 그때는 유료 플랜이나 D1 으로 옮기면 됩니다.

---

## 7. 고치고 다시 올리기

- GitHub에 연결해 두면: 파일을 수정해 `main` 브랜치에 커밋·푸시 → 자동 재배포.
- 폴더를 직접 올리는 방식이면: Cloudflare 프로젝트 → **Create new deployment** → 폴더 다시 업로드.
- `wrangler` 를 쓰는 경우: 저장소 폴더에서 `npx wrangler deploy --assets=.`
- 이전 배포는 기록에 남아 있어서 문제가 생기면 되돌릴 수 있습니다.

---

## 7. 폴더 구조

```
stain-rx-web/
├─ index.html                 메인 (검색 + 공간/상황 필터 + 37장 카드)
├─ recipes/
│   ├─ burnt-pot.html                 탄 냄비 바닥
│   ├─ kimchi-container-stain.html    김치통 양념 배임
│   ├─ ...
│   ├─ winter-static-electricity.html 겨울 정전기
│   ├─ window-condensation.html       창문 결로
│   ├─ black-coat-lint.html           코트 먼지·털
│   ├─ sink-drain-clog.html           막힌 세면대
│   ├─ oil-stain-clothes.html         옷 기름얼룩
│   ├─ towel-absorb-restore.html      뻣뻣한 수건
│   ├─ clay-pot-detergent.html        뚝배기 세제 거품
├─ assets/
│   ├─ style.css              공통 디자인
│   ├─ favicon.svg
│   ├─ img/*.jpg              카드·본문 이미지 (720×1280)
│   └─ og/*.jpg               공유 카드 이미지 (1200×630)
├─ sitemap.xml                주소 38개
├─ worker.js                  /api/track · /api/stats (방문·클릭 집계)
├─ _redirects                 정리한 옛 주소 → 메인 301
├─ robots.txt
├─ wrangler.jsonc             Cloudflare Workers 배포 설정 (main·assets·KV)
├─ _build/                    생성기·검수 스크립트 (배포에는 영향 없음)
├─ DEPLOY_GUIDE.md            이 문서
└─ set_domain.py              주소 일괄 변경 도우미
```

---

## 8. 자주 하는 실수

| 증상 | 원인 | 해결 |
|---|---|---|
| 화면이 글자만 나온다 | CSS 폴더가 빠졌다 | `assets` 폴더째 올렸는지 확인 |
| 첫 화면이 404 | `index.html`이 하위 폴더에 있다 | zip 최상위에 `index.html`이 오게 다시 압축 |
| 이미지가 깨진다 | `img` 폴더가 빠졌다 | `assets/img` 전체 업로드 |
| 검색에 안 나온다 | 주소(canonical)가 실제 주소와 다르거나 사이트맵 미제출 | 3번·5번 단계 진행 |
| 링크를 눌러도 쿠팡 홈만 나온다 | 단축 링크가 아닌 일반 주소 | 파트너스에서 **짧은 링크** 복사 |
| 배포는 됐는데 옛 화면이 보인다 | 캐시 또는 배포 실패 | Cloudflare **Deployments** 에서 최신 배포 확인 후 새로고침 |

---

## 9. 마지막 체크리스트

- [ ] `https://stain-rx-web.1min-salim-kr.workers.dev` 접속 → 메인 화면 정상 (카드 37장)
- [ ] 카드 하나 눌러서 처방 페이지 정상 (이미지·버튼 포함)
- [ ] 검색창에 `어그부츠`·`가습기`·`성에` 를 넣어 해당 처방이 나오는지 확인
- [ ] 주소가 `stain-rx-web.1min-salim-kr.workers.dev` 와 다르면 3번 단계(주소 바꾸기) 완료
- [ ] 구글 서치 콘솔 + 네이버 서치어드바이저 등록, `sitemap.xml` 제출
- [ ] 쿠팡파트너스 링크를 넣은 페이지만 다시 배포 확인
