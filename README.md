# csdeal185 — 오늘의 가성비 · 핫딜 추천템 모음

인스타그램 프로필 링크(`@csdeal185`)로 연결되는 모바일용 핫딜 모음 페이지입니다.

- 사이트: <https://edpm1284-alt.github.io/csdeal185/>
- 운영: 매일 아침·저녁 새로 찾은 가성비 상품을 맨 위에 추가

이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.

## 상품 추가 방법

데이터는 `data.json` 하나만 고치면 됩니다. `index.html` 은 자동 생성 파일입니다.

```bash
# 방법 1 — 도우미 스크립트 (이미지 자동 리사이즈·복사 + 빌드까지)
python3 add-item.py --name "상품명" --category 생활가전 \
  --list 49900 --sale 24900 --url https://link.coupang.com/a/xxxxx \
  --image ~/downloads/item.png --note "한 줄 설명"

# 방법 2 — data.json 의 items 맨 위에 직접 추가 후
python3 build.py
```

## 배포

```bash
bash push.sh "add: 상품명"     # 빌드 + 커밋 + 푸시
```

`push.sh` 는 `GITHUB_PAT` 환경변수(금고 secret)로 인증합니다. 같은 PC의 일반
`git push` 는 공용 프록시가 다른 계정 자격증명으로 덮어써 403이 날 수 있습니다.

## 가격 최신화

`data.json` 의 각 상품에는 `priceCheckedAt`(가격을 확인한 시각)이 있고, 카드에
"12.14 19:16 기준"으로 표시됩니다. 하루 두 번(오전·저녁) 가격과 품절 여부를 다시
확인해 이 값을 갱신합니다.

## 구성

| 파일 | 역할 |
| --- | --- |
| `data.json` | 상품 데이터(맨 위가 최신) 및 사이트 문구 |
| `template.html` | 페이지 템플릿 |
| `build.py` | data.json → index.html 생성 |
| `add-item.py` | 상품 추가 도우미 |
| `push.sh` | 빌드 + 커밋 + 푸시(프록시 우회) |
| `mobile-preview.html` | 390×844 폰 프레임 미리보기 |
| `assets/` | 상품 이미지(외부 핫링크 차단 방지를 위해 저장소에 직접 보관) |

## 유의사항

- 제휴 링크는 쿠팡파트너스 단축 링크(`https://link.coupang.com/...`)만 사용합니다.
- 모든 페이지에 공정위 대가성 문구를 유지합니다.
- 가격은 등록 시점 기준이며 변동될 수 있다는 안내를 하단에 표시합니다.
