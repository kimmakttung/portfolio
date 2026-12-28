// Everything the site says. Edit text here; the scene and layout read from it.
// `points` are the 2-3 facts on the panel; `sheet` is what opens on click.
export const SECTIONS = [
  {
    id: 'story', menu: '이야기', name: '기획자 이야기', accent: '#ff5a5f', light: '#ff8a70',
    title: '김도현',
    line: '사람과 문화, 브랜드를 연결하는 마케팅·기획을 지향합니다.',
    points: ['부산외국어대학교 4학년', '한일문화콘텐츠전공', 'JLPT N1'],
    more: '이야기 더 보기',
    sheet: {
      images: [['assets/profile.webp', '밤거리의 턱에 앉아 옆을 바라보는 김도현', 900, 1200]],
      facts: [
        ['학교', '부산외국어대학교 일본어융합학부 한일문화콘텐츠전공 4학년'],
        ['언어', '한국어, 일본어(JLPT N1)'],
        ['교환유학', '아오모리주오가쿠인대학교'],
      ],
      parts: [
        ['시작', '중학생 때 본 애니메이션으로 일본어를 시작했습니다. 대학에서 일본어와 문화콘텐츠를 함께 배우고, 아오모리로 교환유학을 떠났습니다.'],
        ['현장', '국제교류 행사의 한국 부스를 미술관처럼 꾸몄고, 보육원에서는 풍물 모자로 한국 수업을 열었습니다. 악기를 빌릴 수 없게 되자 소재를 바꾼 수업이었습니다.'],
        ['지금', '사람을 직접 만나며 익힌 감각을 웹과 앱 기획으로 옮기고 있습니다.'],
      ],
    },
  },
  {
    id: 'clario', menu: 'CLARIO', name: 'CLARIO', accent: '#6fb8f0', light: '#c9cba4',
    screen: 'assets/screen-clario.webp',
    title: 'CLARIO',
    line: '여러 언어로 보는 대학 생활 안내 사이트',
    points: ['청해진 연수프로그램 수업 결과물', '2026년 12월 18일 발표 완료', '유학생 9명 직접 인터뷰'],
    more: 'CLARIO 자세히 보기',
    sheet: {
      images: [
        ['assets/clario-cover.webp', 'CLARIO 첫 화면. 책상 위에 남색 글로벌 여권이 세워져 있습니다.', 1440, 810],
        ['assets/screen-clario.webp', '여권을 펼친 메뉴 화면. 유학 준비, 캠퍼스 생활, 질문과 교류로 나뉩니다.', 1440, 810],
      ],
      facts: [['맡은 일', '기획과 디자인 (2인 팀)'], ['과정', '청해진 연수프로그램 수업'], ['상태', '2026년 12월 18일 발표 완료']],
      parts: [
        ['문제', '유학생은 입학 조건과 학비, 서류, 캠퍼스 생활 정보를 자기 언어로 찾기 어렵습니다. 재학 중인 6개국 유학생 9명을 직접 만나 학교와 부산 생활에서 겪는 어려움을 들었습니다.'],
        ['판단', '번역만으로는 부족하다고 봤습니다. 읽은 다음 무엇을 언제까지 해야 하는지, 정보의 출처와 확인한 날짜는 언제인지 함께 보여야 했습니다.'],
        ['실행', '여권을 펼치면 유학 준비, 캠퍼스 생활, 질문과 교류로 이어지는 메뉴가 나옵니다. 한국에 오기 전 학생에게는 마감일이 있는 준비 체크리스트를, 다니고 있는 학생에게는 캠퍼스 지도와 학교 이용 안내를 마련했습니다.'],
      ],
    },
  },
  {
    id: 'yorimichi', menu: 'YORIMICHI', name: 'YORIMICHI', accent: '#ffab5e', light: '#ff6a3d',
    screen: 'assets/screen-yorimichi.webp',
    title: 'YORIMICHI',
    line: '이용 시간과 기분을 반영한 여행지 추천 서비스',
    points: ['해커톤 최우수상 우승', '3인 팀 작품', '기획과 디자인 담당'],
    more: 'YORIMICHI 자세히 보기',
    sheet: {
      video: ['assets/yorimichi-draw.mp4', 'assets/yorimichi-lantern.webp', '강가의 등불이 떠올라 縁 불꽃으로 터지고 오늘의 코스가 나오는 실제 화면'],
      facts: [['수상', '2026 일본 IT기업과 함께하는 해커톤 대회 최우수상'], ['팀', '3인 팀 작품'], ['맡은 일', '기획과 디자인']],
      parts: [
        ['문제', '일본 여행 중 겪는 어려움을 해결하는 것이 공통 과제였습니다. 너무 일찍 도착했거나 늦어서 애매하게 뜨는 시간, 그리고 몰라서 들어가지 못하는 축제 두 가지를 골랐습니다.'],
        ['판단', '두 문제를 하나로 합쳤습니다. 뜬 시간에 근처의 축제와 놀거리, 맛집을 우연처럼 만나게 하는 방식입니다. 이름은 가는 길에 잠깐 들른다는 뜻의 일본어입니다.'],
        ['실행', '밤 강가의 등불 하나가 떠올라 인연을 뜻하는 글자 縁으로 터집니다. 등불은 일본 축제의 상징이고, 縁은 우연한 만남이라는 컨셉에 맞춰 골랐습니다.'],
      ],
      links: [['서비스 열기', 'https://yorimichi.duckdns.org'], ['GitHub 저장소', 'https://github.com/BigStep02/YoriMichi']],
    },
  },
  {
    id: 'jeju', menu: '제주신화', name: '제주신화 IP 기획', accent: '#74d6ac', light: '#8f86e8',
    screen: 'assets/screen-jeju.webp',
    title: '제주신화 IP 기획',
    line: '제주 신화를 직접 움직여 보는 게임으로',
    points: ['제주 신화 바탕', '2.5D 픽셀 액션 게임 기획', '주인공은 심방'],
    more: '제주신화 자세히 보기',
    sheet: {
      images: [['assets/screen-jeju.webp', '제주 바다와 오름 앞에서 옷자락을 바람에 날리는 심방 일러스트', 1280, 720]],
      facts: [['바탕', '제주 신화'], ['형식', '2.5D 픽셀 액션 게임 기획'], ['주인공', '심방']],
      parts: [['기획', '심방은 제주에서 굿을 이끄는 사람입니다. 읽는 이야기였던 제주 신화를, 심방이 되어 직접 움직여 보는 게임으로 옮기는 기획입니다.']],
    },
  },
  {
    id: 'contact', menu: '연결', name: '새로운 연결', accent: '#cbb0f0', light: '#ffb98a',
    title: '새로운 연결',
    line: '함께할 다음 이야기를 기다립니다.',
    // Put the address or number in the third place to fill a blank, for example
    // ['이메일', 'mailto:me@example.com', 'me@example.com']
    contacts: [
      ['GitHub', 'https://github.com/kimmakttung', 'github.com/kimmakttung'],
      ['이메일', '', ''],
      ['전화번호', '', ''],
    ],
  },
];
