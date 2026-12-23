# Lemmings R 0.9.1

[English](README.md) | 한국어 &nbsp; / &nbsp; [GitHub Pages 데모](https://jvisualschool.github.io/ohmylemmings/) &nbsp; / &nbsp; [웹에서 플레이](https://jvibeschool.org/LemmingsR/) &nbsp; / &nbsp; [PC에 내려받기](#pc에-내려받기) &nbsp; / &nbsp; [120개 스테이지 안내](guide/stages.ko.md)

동굴 안으로 레밍 열 마리가 떨어집니다. 출구는 한 층 아래에 있고, 레밍들은 멈출 줄 모르고 걷습니다. 어느 지점에서 바닥을 파야 모두 무사히 내려갈 수 있을까요?

![아래쪽에 노란 게임 시작 버튼이 있는 Lemmings R 첫 화면](guide/splash.png)

Lemmings R은 [Edward Kim과 기여자들의 Oh My Lemmings](https://github.com/edwardkim/ohmylemmings) 소스를 바탕으로 만들었습니다. 정진호는 배낭 캐릭터 모델링과 리깅, 애니메이션, UI, BGM, 사운드를 담당했습니다. 스테이지마다 배경음악을 한 곡씩 배정했습니다. [전체 제작 및 권리 고지](CREDITS-AND-RIGHTS.md)

## PC에 내려받기

바로 해 보려면 [웹에서 플레이](https://jvibeschool.org/LemmingsR/)를 누르세요. 인터넷 없이 즐기려면 이 저장소의 휴대용 배포 파일을 받으세요. ZIP에는 실행기, 원본 DOS VGA 파일 28개, 스테이지 음악 120곡과 일시정지 음악이 들어 있습니다. 압축을 풀면 브라우저에서 오프라인으로 플레이할 수 있습니다.

1. 이 저장소의 GitHub 첫 화면에서 [Releases]를 누르세요. 최신 배포판의 [Assets]를 펼치고 `LemmingsR-0.9.1-Portable.zip`을 찾으세요. 아직 파일이 보이지 않으면 웹에서 먼저 플레이하세요. [Source code]와 [Code → Download ZIP]은 개발자용입니다.
2. 파일 탐색기에서 내려받은 ZIP을 우클릭하고 [모두 압축 풀기]를 선택하세요. 압축 파일까지 보관하려면 약 1.5GB의 여유 공간을 확보하세요. 압축을 푼 `LemmingsR` 폴더를 엽니다.
3. 인텔 또는 AMD 64비트 Windows PC에서는 `Play.exe`를 더블클릭하세요. 실행 창은 그대로 두세요. 브라우저가 자동으로 열리지 않으면 창에 표시된 `http://127.0.0.1`로 시작하는 주소 전체를 Chrome이나 Edge에 붙여 넣으세요.
4. 준비가 끝나면 노란색 [게임 시작] 버튼을 누르세요. 게임을 마칠 때는 브라우저 탭을 닫고 실행 창에서 [Ctrl + C]를 누르세요.

실행기는 `game/data`의 DOS 파일을 읽습니다. 동봉된 파일 목록은 `game/data/FILES.txt`에서 확인할 수 있습니다.

<details>
<summary>Mac이나 Linux를 사용하거나 실행기가 차단된 경우</summary>

Apple Silicon Mac에서는 압축을 푼 폴더 안의 `Play-Mac`을 열 수 있습니다. 두 실행기에는 디지털 서명이 없습니다. 출처를 확인한 파일만 사용하세요. 실행이 차단되면 이미 설치된 Python 3을 이용해도 됩니다. `game` 폴더가 보이는 위치에서 터미널을 열고 운영체제에 맞는 명령 한 줄을 실행하세요.

Windows

```powershell
py -3 -m http.server 8081 --bind 127.0.0.1 --directory game
```

macOS 또는 Linux

```sh
python3 -m http.server 8081 --bind 127.0.0.1 --directory game
```

터미널을 열어 둔 채 [내 PC에서 게임 열기](http://127.0.0.1:8081/)를 누르세요. 8081 포트가 이미 사용 중이면 명령과 주소에서 모두 8082로 바꾸세요. 종료는 [Ctrl + C]입니다.

</details>

## 첫 번째 레밍 구하기

![Fun 01에서 위층에 있는 레밍 두 마리와 아래층 오른쪽 출구, 주황색으로 선택된 Digger](guide/play.png)

1. [Fun 01 / JUST DIG!]에서 시작하세요. 아래 통로 오른쪽에 횃불 두 개가 달린 문이 출구입니다.
2. 화면 하단의 [Digger]를 누르거나 키보드에서 [D]를 누르세요. 첫 레밍이 아래 통로 위의 흙바닥을 걸을 때 레밍을 클릭하세요. 배정에 성공하면 초록색 체크가 뜹니다.
3. 바닥에 구멍이 뚫리면 뒤따라오는 레밍들도 아래로 떨어집니다. 5분 안에 10명 중 한 명을 구하면 성공입니다. 다음에는 10명 전원 구출에 도전해 보세요.

기술 옆의 숫자는 남은 사용 횟수입니다. 단축키를 쓰기 전에 게임 화면 안쪽을 한 번 클릭하세요. [Space]는 일시정지와 재개, [R]은 다시 시작, [Enter]는 성공 후 다음 단계로 이동입니다. [←]와 [→]로 화면을 옮기고, [↑]와 [↓]로 전체 게임 속도를 50%부터 200%까지 10%씩 바꿀 수 있습니다.

| 키 | 기술 | 사용 방법 |
| --- | --- | --- |
| [C] | Climber, 등반 | 먼저 보낼 레밍이 수직 벽을 오르게 합니다. |
| [F] | Floater, 우산 | 높은 곳에서 떨어지는 레밍에게 우산을 줍니다. |
| [E] | Bomber, 폭파 | 카운트다운 후 주변을 폭파합니다. 해당 레밍을 잃습니다. |
| [K] | Blocker, 차단 | 길을 만드는 동안 뒤따르는 레밍을 돌려보냅니다. |
| [U] | Builder, 계단 쌓기 | 절벽 끝에 닿기 조금 전부터 계단을 쌓습니다. |
| [B] | Basher, 수평 굴착 | 앞을 가로막는 벽에 수평 통로를 만듭니다. |
| [M] | Miner, 대각 굴착 | 앞쪽 아래로 비스듬히 굴을 팝니다. |
| [D] | Digger, 땅 파기 | 발밑을 수직으로 팝니다. |

## 스테이지 고르기

오른쪽 위의 난이도와 번호를 누르세요. 난이도를 선택하면 지형의 특징이 보이는 그림 30장이 나옵니다. [Esc]로 창을 닫으면 하던 게임으로 돌아갑니다. 다른 스테이지를 고르면 새로 시작합니다.

![난이도 탭 네 개와 6열 5행으로 배치한 Fun 스테이지 30개](guide/fun.png)

| 난이도 | 추천 첫 도전 |
| --- | --- |
| [Fun 01–30](guide/stages.ko.md#fun) | 첫 일곱 단계에서 기술을 익힌 뒤 동굴과 숲에서 조합해 보세요. |
| [Tricky 01–30](guide/stages.ko.md#tricky) | Tricky 15를 Fun 01과 비교해 보세요. 같은 동굴에 이번엔 폭탄이 주어집니다. |
| [Taxing 01–30](guide/stages.ko.md#taxing) | Taxing 29에서 계단 다섯 번만으로 익숙한 물길을 건너 보세요. |
| [Mayhem 01–30](guide/stages.ko.md#mayhem) | Mayhem 03의 1분 도전과 마지막 산에서 두 무리를 합치는 도전을 해 보세요. |

[전체 스테이지 길잡이](guide/stages.ko.md)에는 각 스테이지의 구출 목표, 제한 시간, 눈여겨볼 점과 곡명을 담았습니다. 더 자세한 공략은 [나무위키의 레밍즈 스테이지 일람](https://namu.wiki/w/%EB%A0%88%EB%B0%8D%EC%A6%88/%EC%8A%A4%ED%85%8C%EC%9D%B4%EC%A7%80%20%EC%9D%BC%EB%9E%8C)에서 볼 수 있습니다.

## 배경음악 듣기

오른쪽 위 톱니바퀴에서 [배경음악 듣기]를 선택하세요. 스테이지 번호나 곡명으로 검색하고 난이도별로 골라 들을 수 있습니다. [일시정지] 탭에는 〈동굴의 숨〉이 있습니다. 스테이지 120곡과 일시정지 음악은 압축 파일에 모두 들어 있습니다. 효과음은 [효과음 확인]에서 따로 들어 보세요.

![Fun 01 삽질 스윙을 재생하는 음악 화면과 오른쪽 위 검색창](guide/music.png)

## 문제가 생기면

- 화면이 비어 있으면 압축을 모두 풀었는지 확인하세요. `index.html`을 직접 열었다면 탭을 닫고 실행 창에 표시된 주소를 이용하세요.
- 소리가 들리지 않으면 오른쪽 위 스피커, 톱니바퀴의 [음량 설정], 브라우저 탭의 음소거 상태를 확인하세요.
- 실행기에 누락되거나 호환되지 않는 파일명이 나오면 ZIP 전체를 새 폴더에 풀고 다시 실행하세요.

## 원본 소스와 제작 정보

[edwardkim/ohmylemmings](https://github.com/edwardkim/ohmylemmings)의 Rust 게임 코어와 WebAssembly 웹 앱을 사용했습니다. 원본 소스를 만든 Edward Kim과 기여자들께 감사드립니다. [MIT 라이선스](LICENSE)와 [제3자 고지](THIRD_PARTY_NOTICES.txt)를 함께 제공합니다. 원작 레밍스는 DMA Design이 개발했으며, 원본 설명서에는 Psygnosis Ltd.가 1991년 저작권자로 표기돼 있습니다. 동봉한 DOS 파일과 원작 자산은 프로젝트의 MIT 라이선스 적용 범위 밖에 있습니다. 파일 28개의 출처와 권리 범위는 권리 고지에서 확인할 수 있습니다. [원본 설명서 18쪽](https://www.dosdays.co.uk/media/games/lemmings/Lemmings%20-%20Manual.pdf#page=18) | [DOS 데이터 권리 고지](DOS-DATA-RIGHTS.txt)

OPL 라이선스, 소스 압축 파일과 재빌드 안내는 배포 파일 안의 `game/` 폴더에 있습니다. 실행기가 연 주소 뒤에 `audio-license.html`을 붙여 확인할 수 있습니다. 실행기에 사용한 Go 표준 라이브러리의 라이선스는 `GO-LICENSE.txt`에 있습니다.
