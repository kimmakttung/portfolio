# conect labo 3D 연구실

스크롤로 원형 테이블(round table)을 한 바퀴 도는 포트폴리오. 빌드 과정 없이 정적 파일로 열린다.

    python3 -m http.server      # 저장소 루트에서 실행한 뒤 / 열기

| 고칠 것 | 파일 |
| --- | --- |
| 문구, 칩, 상세 시트, 연락처 빈칸 | `js/content.js` |
| 카메라가 멈추는 자리와 날아가는 길 (`via` 지나는 곳, `roll` 기울기, `phone`은 휴대폰용) | `js/path.js` |
| 장면, 스크롤, 클릭, 화질 자동 조절 | `js/lab.js` |
| 홀로그램 화면(hologram screen)의 위치와 유리 효과 | `js/holo.js` |
| 파일 받기와 로딩 진행률 | `js/load.js` |
| 구운 빛, 반사 | `js/room-light.js` |
| 레이아웃과 색 | `style.css` |

페이지 자체는 저장소 루트의 `index.html`이고, `<base href="lab3d/">`로 이 폴더의 파일을 쓴다. 이전 첫 화면은 `room.html`에 남아 있다.

`vendor/`는 three.js r188(MIT, esbuild로 압축)과 GSAP 3.15.1(standard license) 사본이다.

## 전시관(gallery hall)에 그림 걸기

그림을 `assets/`에 넣고 `js/content.js`에서 그 기획의 `image: ''`에 경로를 적는다(16:9 권장). 전시관과 상세 화면에 함께 걸린다. 액자를 옮기려면 `3d/blender/gallery_hall.py`와 `js/path.js`의 `PICTURES`를 같이 바꾼다.

## 모델과 빛 다시 만들기

`3d/blender/build.py`로 `lab.blend`를 만든 뒤:

    python 3d/blender/bake.py OUT 64          # CPU 4코어에서 약 4분
    node 3d/optimize.mjs OUT/lab.baked.glb lab3d/assets/lab.glb   # 필요한 패키지는 파일 첫머리에

`OUT/light_*.png`는 WebP(quality 92)로 바꿔 `lab3d/assets/`에, `OUT/books.json`은 그대로 넣는다.
파일 크기가 바뀌면 `js/load.js`의 `FILES`(로딩 진행률 계산용)도 맞춘다.

claude.ai 아티팩트는 `.glb`를 내주지 않아서, 그곳에 올릴 때만 `lab.glb` 대신 base64 한 줄을 담은 `assets/lab.glb.json`(`["..."]`)을 올린다.

## 막대그래프

상세 화면의 그래프는 `js/content.js`의 `sheet.chart`에 있습니다. 전체 인원(`total`)과 항목별 인원(`rows`)만 고치면 됩니다.

## 1분 요약

내용은 `js/content.js`의 `SUMMARY`에 있습니다. `works`와 `others`의 `id`는 같은 파일의 `SECTIONS` 항목을 가리킵니다. 주소 끝에 `#summary`를 붙이면 요약이 바로 열립니다.

## 언어 (한국어, 일본어, 영어, 네팔어, 중국어 간체와 번체, 베트남어)

한국어만 고치면 됩니다. `main`에 올라가면 GitHub Actions(`.github/workflows/translate.yml`)가 Gemini API로 새 문구를 번역해 `js/words.js`에 넣고 사이트에 반영합니다. 번역이 들어가기 전까지는 그 문구만 한국어로 보입니다.

- 저장소 Settings > Secrets and variables > Actions에 `GEMINI_API_KEY`가 있어야 합니다. 키는 [Google AI Studio](https://aistudio.google.com/apikey)에서 만듭니다.
- 번역을 직접 고치려면 `js/words.js`에서 그 줄을 고칩니다. 이미 있는 줄은 자동 번역이 바꾸지 않습니다. 다시 번역시키려면 그 줄을 지웁니다.
- 손으로 돌리기: `GEMINI_API_KEY=... node lab3d/translate-words.mjs`, 빠진 번역 찾기: `node lab3d/check-words.mjs`

주소 끝에 `?lang=ja`(`en`, `ne`, `zh-Hans`, `zh-Hant`, `vi`, `ko`)를 붙이면 그 언어로 열립니다. 적지 않으면 방문자가 고른 언어, 브라우저 언어 순서로 정합니다. 원형 테이블 화면의 글자는 `js/panels.js`가 다시 그립니다.
