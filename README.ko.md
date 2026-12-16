<p align="center"><img src="assets/hero.ko.png" alt="JSON 파일 하나를 넣으면 이중 언어 포트폴리오가 나와요. 홈페이지 Lighthouse 100, 실측." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.12-338ced?style=flat-square" alt="Python 3.12">
  <img src="https://img.shields.io/badge/tests-12_passing-00a888?style=flat-square" alt="테스트 12개 통과">
  <img src="https://img.shields.io/badge/Lighthouse-100%2F100%2F100%2F100-e76624?style=flat-square" alt="Lighthouse 4개 항목 모두 100">
</p>

<h1 align="center">🌐 5초 만에 만드는 이중 언어 포트폴리오,<br>Lighthouse 모든 항목 100점.</h1>

<h3 align="center">작은 파이썬 스크립트가 <code>items.json</code> + <code>i18n.json</code>을 언어 전환 버튼이 있는 영어/한국어 정적 포트폴리오로 바꿔 줘요. GitHub Pages에 바로 올릴 수 있어요.<br>아래 숫자는 추정이 아니라 들어 있는 예시 사이트에서 직접 잰 값이에요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>💯 100</h2><b>Lighthouse 네 항목 모두</b><br><sub>4개 페이지, 모바일 설정, 3회 중앙값</sub></td>
<td align="center" width="33%"><h2>⏱️ 5.1초</h2><b>24페이지 빌드 시간</b><br><sub>프로젝트 8개, 2개 언어, 처음부터 5회 중앙값</sub></td>
<td align="center" width="33%"><h2>📦 108 KB</h2><b>홈 첫 화면 전송량</b><br><sub>요청 8개, 웹폰트 없음, 스크립트 827바이트 하나</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-한계">⚠️ 한계</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/screenshot.ko.png" alt="만들어진 홈 화면: 영어(/)와 한국어(/ko/)를 나란히" width="100%"></p>

> [!NOTE]
> 이 저장소의 인물, 프로젝트, 그림은 모두 가상이에요. 그림은 `tools/make_samples.py`가 도형만으로 그렸고 사진은 없어요. 본인 것으로 바꿔 쓰세요.

<p align="center"><img src="assets/toggle.gif" alt="작업 목록을 거르고, 영어에서 한국어로 갔다가 다시 돌아오는 모습" width="88%"></p>

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

왼쪽은 직접 쓰는 `items.json` 데이터예요(한국어 문구는 ...로 줄였어요). 오른쪽은 `python build.py`가 이 데이터로 만든 영어·한국어 페이지예요. `python analysis/before_after.py`로 다시 만들어요.

## 🤔 왜 만들었나요

포트폴리오 빌더는 대개 프레임워크, 테마, 빌드 도구를 요구하고, 두 번째 언어는 뒷전이에요. 이 도구는 파이썬 파일 하나, JSON 파일 둘, 스타일시트 하나예요. `i18n.json`의 첫 언어가 기본 언어로 사이트 루트에 놓이고, 나머지 언어는 `/ko/`, `/ja/`처럼 자기 폴더를 가져요. 같은 페이지가 같은 주소 구조로 있고, `hreflang`, 사이트맵, 머리글의 언어 전환 버튼이 함께 만들어져요.

| 고치는 파일 | 들어 있는 것 |
|---|---|
| `site.json` | 브랜드, 이메일, 도메인, GitHub Pages용 `base_path`, 프로필 링크 |
| `items.json` | 프로젝트: 그림 하나, 선택 갤러리, 언어별 제목·설명·역할 |
| `i18n.json` | 사이트의 모든 문구, 언어별 블록 하나씩 |
| `methods.json` | 프로젝트별 "만든 과정" 단계(선택) |
| `src/` | `style.css`, `app.js`(분류 필터), 내 이미지 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="python build.py와 python -m pytest -q의 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/bilingual-portfolio   # 또는 이 저장소를 템플릿으로 사용
cd bilingual-portfolio
pip install -r requirements.txt           # Pillow, 테스트용 pytest
python build.py --base-path ""            # site/ 생성, 루트에서 링크가 동작
python -m http.server -d site 8000        # http://localhost:8000 에서 확인
```

GitHub 프로젝트 페이지로 올릴 때는 `site.json`의 `base_path`를 `/저장소이름`(기본값 `/bilingual-portfolio`)으로 두고 `python build.py`만 실행하세요. 들어 있는 워크플로 `.github/workflows/pages.yml`이 테스트, 빌드, `site/` 배포를 해 줘요. 자세한 순서는 [docs/DEPLOY.md](docs/DEPLOY.md)에 있어요.

## 📊 결과

한 대의 PC, 하루(2026-12-14)에 쟀어요. Windows 11, AMD64 데스크톱(Family 25 Model 97), Python 3.12.8, Chrome 156 위의 Lighthouse 13.8.0 기본 모바일 설정, 로컬 `http.server` 대상이에요. `python analysis/measure.py`로 다시 잴 수 있고, 원본 숫자는 [analysis/results.json](analysis/results.json)에 있어요.

- **Lighthouse 100 / 100 / 100 / 100**(성능, 접근성, 권장 사항, SEO): 영어 홈, 작업 목록, 프로젝트 페이지, 한국어 홈에서 페이지당 3회 중앙값이에요. 한국어 홈 3회 중 1회는 성능이 80이었는데 이유는 찾지 못했어요.
- **108 KB**: 홈 첫 화면 전송량(이미지 93 KB), 작업 목록 155 KB, 프로젝트 페이지 43~47 KB.
- **5.1초**: 24페이지를 처음부터 빌드하는 중앙값(5회 범위 4.4~6.4초). 거의 전부가 이미지를 WebP로 바꾸는 시간이에요. 한 번 달궈진 프로세스에서 이미지 2.3초, HTML 24페이지 쓰기 0.03초였어요.
- **재다가 레이아웃 흔들림 두 개를 찾아 고쳤어요.** 처음엔 긴 포스터 페이지가 CLS 0.333, 작업 목록이 0.082였어요. 원인은 높이를 잡지 않은 `width:auto` 이미지와, 스크립트가 돈 뒤에야 나타나는 필터 줄이었어요. 위 숫자는 고친 뒤 값이에요.

<table><tr>
<td width="50%"><img src="assets/fig-lighthouse.ko.png" alt="그림 1 Lighthouse 점수"><br><sub><b>그림 1</b> Lighthouse 점수, 4페이지 × 4항목 모두 100(3회 중앙값).</sub></td>
<td width="50%"><img src="assets/fig-weight.ko.png" alt="그림 2 첫 화면 전송량"><br><sub><b>그림 2</b> 첫 화면 전송량: 홈 108 KB, 작업 목록 155 KB, 프로젝트 페이지 43 KB(영어).</sub></td>
</tr><tr>
<td><img src="assets/fig-build.ko.png" alt="그림 3 빌드 시간"><br><sub><b>그림 3</b> 24페이지 빌드 시간, 처음부터 5회, 중앙값 5.07초.</sub></td>
<td><img src="assets/fig-lcp.ko.png" alt="그림 4 Largest Contentful Paint"><br><sub><b>그림 4</b> 모바일 제한 모의 환경에서 LCP 1.04~1.19초, CLS 0.</sub></td>
</tr></table>

## ⚙️ 동작 방식

- **데이터 흐름 하나.** `build.py`가 JSON 세 개를 읽고, 이미지마다 원본 크기 WebP(최대 1800px), 900px 썸네일, 항목의 `focus` 지점을 중심으로 자른 1200 x 630 공유 카드를 만든 뒤 순수 HTML을 써요.
- **언어는 데이터예요.** `LANGS`는 `i18n.json`의 키 목록이에요. 그곳에 블록 하나를 더하고 `items.json`에 언어별 값을 하나씩 넣으면 전환 버튼, 사이트맵, `hreflang`에 새 언어가 나타나요. 언어를 추가해 빌드하는 테스트도 있어요.
- **검색과 공유.** 정식 URL, `x-default`가 있는 `hreflang`, 대체 언어가 든 XML 사이트맵, Open Graph 카드, 페이지별 JSON-LD(`Person`, `VisualArtwork`).
- **레이아웃 흔들림 없음.** 모든 `<img>`에 `width`, `height`, `aspect-ratio`가 있고, 긴 이미지 규칙은 너비를 명시해요. 모든 이미지 태그를 검사하는 테스트가 있어요.
- **테스트(12개).** 빌드가 0으로 끝나는지, 모든 i18n 키가 모든 언어에 있는지, 깨진 내부 링크가 없는지(`base_path` 있을 때와 없을 때), 없는 이미지 파일이 없는지, HTML에 외부 요청·추적 코드가 없는지, 언어 추가가 되는지, 이 스크립트가 만들지 않은 폴더는 지우기를 거부하는지를 확인해요.

## 🛠️ 내 것으로 바꾸기

- `site.json`, `i18n.json`을 고치고, `items.json`의 항목을 바꾸고, 그림을 `src/`에 넣은 뒤 `python build.py`를 실행해요.
- 내 이미지가 생기면 `tools/make_samples.py`와 `src/images/*`를 지워요. 프로필 사진은 `src/me.webp`(정사각형), 공유 카드는 1200 x 630 크기로 `src/me-og.jpg`에 둬요.
- `python build.py --out DIR --base-path ""`는 다른 폴더에 빌드해요. 커스텀 도메인에 쓸 때 맞아요.

## ⚠️ 한계

- 이미지 전용이에요. 영상, CMS, 검색, RSS, 다크 모드, 오른쪽에서 왼쪽으로 쓰는 언어 레이아웃은 없어요.
- 예시 그림은 단순한 도형이에요. 사진이 많은 포트폴리오는 108 KB보다 훨씬 무거워져요. WebP로 바꾸지만 900px 썸네일 아래로는 줄이지 않아요.
- Lighthouse는 로컬 파이썬 서버에서 돌렸어요. TLS, HTTP/2, 압축, CDN이 없어서 GitHub Pages에서는 전송량이 더 작고(gzip) 지연 시간은 다를 거예요.
- 한 대의 PC, 하루, 페이지당 3회예요. 한국어 홈 1회가 80점이었고 원인은 몰라요.
- 글꼴은 시스템 글꼴 묶음(한국어는 Pretendard, Apple SD Gothic Neo, 맑은 고딕)이라 OS마다 조금 다르게 보여요.
- GitHub Actions 워크플로는 실행해 보지 않았어요. 공식 Pages 액션을 따랐지만 여기서는 시험하지 못했어요.

## ⭐ 도움이 됐다면

저장소에 별을 눌러 주세요. 추가한 언어가 있다면 이슈로 알려 주세요.

## 📄 라이선스

MIT
