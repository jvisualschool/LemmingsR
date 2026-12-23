# Lemmings R 0.9.1 | Credits and rights

English | [한국어](#한국어)

Jinho Jung’s role covers character modeling, rigging, animation, UI, background music and sound design. The soundtrack includes 120 stage tracks and one pause theme.

## Original material and software

| Component | Credit and terms | Supporting record |
| --- | --- | --- |
| Original Lemmings and 28 DOS VGA files | Original game by DMA Design. The original manual lists © 1991 Psygnosis Ltd. Original code, graphics, sound, stages and marks are outside the project’s MIT license. Permission for public redistribution of the original files has not been verified. | [DOS data notice](DOS-DATA-RIGHTS.txt), [original manual](https://www.dosdays.co.uk/media/games/lemmings/Lemmings%20-%20Manual.pdf#page=18) |
| Rust game core, WebAssembly app and upstream app icon | Edward Kim and Oh My Lemmings contributors. MIT applies to project-authored code and the upstream icon under its asset record. | [Upstream](https://github.com/edwardkim/ohmylemmings), [MIT license](LICENSE) |
| Existing HD terrain, props, hazards, backgrounds and remaining upstream artwork | Credits follow the Oh My Lemmings asset records. These include generated art and assets based on the original game. The upstream code license does not establish rights to underlying game material. Stage thumbnails and screenshots show this mixed material. | [Upstream asset records](https://github.com/edwardkim/ohmylemmings/tree/main/assets/remaster) |
| Reference implementations | Eric Langendijk’s Lemmix retains its own notice and conditions. Thomas Zeugner’s Lemmings.ts is MIT, with its separate OPL notice. Those licenses apply to their respective code, with original game assets outside the grants. | [Third-party notices](THIRD_PARTY_NOTICES.txt) |
| OPL synthesis | Nuked-OPL3 by Nuke.YKT, with a Rust port by Tony Gies. LGPL-2.1-or-later. The portable ZIP includes the license, corresponding source and rebuild information in `game/`. | [Library source and terms](https://github.com/nukeykt/Nuked-OPL3), [Third-party notices](THIRD_PARTY_NOTICES.txt) |
| Rust dependencies and native components | Each dependency retains its own terms. The native desktop sources include SDL2 under Zlib, sdl2-sys under MIT with bundled SDL under Zlib, and Symphonia MP3 decoding under MPL-2.0. The portable game uses the web build. | [Third-party notices](THIRD_PARTY_NOTICES.txt) |
| Fonts and interface icons | Noto Sans is SIL OFL 1.1. Lucide retains its ISC notice and the incorporated Feather MIT credit. The file Lemmings Pixel identifies the font family. Its author and redistribution license were not found in the project records reviewed. | [Third-party notices](THIRD_PARTY_NOTICES.txt), [Lucide notice](https://github.com/lucide-icons/lucide/blob/main/LICENSE) |
| Portable launcher | The Go standard library and launcher toolchain retain their license. The ZIP includes `GO-LICENSE.txt`. | [Go license](https://go.dev/LICENSE) |
| Sound production services and instrument material | Sound records identify original procedural foley, ElevenLabs sound effects and Google Gemini-generated voices. Any included third-party library or generated audio follows its applicable terms. The originating ElevenLabs plan was not verified. The package contains rendered recordings. | [ElevenLabs publishing terms](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform), [Gemini API terms](https://ai.google.dev/gemini-api/terms) |
| Stage reading | Stage notes describe the packaged game. NamuWiki is linked for additional reading. Its article remains subject to the source site’s terms. | [NamuWiki stage list](https://namu.wiki/w/%EB%A0%88%EB%B0%8D%EC%A6%88/%EC%8A%A4%ED%85%8C%EC%9D%B4%EC%A7%80%20%EC%9D%BC%EB%9E%8C) |

The ZIP includes the complete existing dependency notices. For the exact source inventory and sound-production records, see `assets/manifests/license_inventory.json` and `crates/lemmings-game/sfx/DELIVERY_MANIFEST.csv` in the source tree or the bundled source archive.

## 한국어

정진호 담당 범위는 [캐릭터 모델링, 리깅, 애니메이션, UI, BGM, 사운드]입니다. 배경음악은 스테이지 120곡과 일시정지 음악 한 곡으로 구성됩니다.

| 항목 | 제작자와 권리 범위 | 근거 |
| --- | --- | --- |
| 원작 레밍스와 DOS VGA 파일 28개 | DMA Design이 원작을 개발했습니다. 원본 설명서에는 © 1991 Psygnosis Ltd.로 표기돼 있습니다. 원작 코드, 그래픽, 소리, 스테이지와 상표는 프로젝트 MIT 적용 범위 밖에 있습니다. 원본 파일의 공개 재배포 허락은 확인되지 않았습니다. | [DOS 데이터 권리 고지](DOS-DATA-RIGHTS.txt), [원본 설명서](https://www.dosdays.co.uk/media/games/lemmings/Lemmings%20-%20Manual.pdf#page=18) |
| Rust 게임 코어, WebAssembly 앱, 기존 앱 아이콘 | Edward Kim과 Oh My Lemmings 기여자들의 작업입니다. 프로젝트 자체 코드와 자산 기록에 MIT로 명시된 기존 앱 아이콘에 해당 라이선스가 적용됩니다. | [원본 저장소](https://github.com/edwardkim/ohmylemmings), [MIT 라이선스](LICENSE) |
| 기존 HD 지형, 시설물, 함정, 배경과 기타 아트 | Oh My Lemmings의 자산 기록에 출처가 나옵니다. 생성 아트와 원작을 바탕으로 한 자산이 들어 있으며, 스테이지 썸네일과 캡처에도 함께 나타납니다. 원작에 대한 권리와 사용 조건은 별도로 적용됩니다. | [기존 HD 자산 기록](https://github.com/edwardkim/ohmylemmings/tree/main/assets/remaster) |
| 참고 구현 | Eric Langendijk의 Lemmix는 자체 이용 조건과 원 고지를 따릅니다. Thomas Zeugner의 Lemmings.ts는 MIT와 별도 OPL 고지를 유지합니다. 라이선스 적용 대상은 해당 코드입니다. | [제3자 고지 전문](THIRD_PARTY_NOTICES.txt) |
| OPL 합성기 | Nuke.YKT의 Nuked-OPL3와 Tony Gies의 Rust 포트를 바탕으로 하며 LGPL-2.1-or-later가 적용됩니다. ZIP의 `game/` 폴더에 전문과 대응 소스, 재빌드 자료가 있습니다. | [합성기 소스와 라이선스](https://github.com/nukeykt/Nuked-OPL3), [제3자 고지 전문](THIRD_PARTY_NOTICES.txt) |
| Rust 의존성과 네이티브 구성 요소 | 라이브러리별 라이선스가 적용됩니다. 네이티브 소스의 SDL2는 Zlib, sdl2-sys는 MIT와 동봉 SDL의 Zlib, Symphonia MP3 디코더는 MPL-2.0을 따릅니다. 휴대용 ZIP은 웹 빌드를 실행합니다. | [제3자 고지 전문](THIRD_PARTY_NOTICES.txt) |
| 글꼴과 UI 아이콘 | Noto Sans는 SIL OFL 1.1입니다. Lucide는 ISC 고지와 Feather의 MIT 고지를 유지합니다. Lemmings Pixel 글꼴 파일은 패밀리명이 확인되며, 제작자와 재배포 라이선스는 확인한 기록에서 찾지 못했습니다. | [제3자 고지 전문](THIRD_PARTY_NOTICES.txt), [Lucide 고지](https://github.com/lucide-icons/lucide/blob/main/LICENSE) |
| 휴대용 실행기 | Go 표준 라이브러리와 빌드 도구의 라이선스를 따릅니다. ZIP에 `GO-LICENSE.txt`를 동봉합니다. | [Go 라이선스](https://go.dev/LICENSE) |
| 사운드 제작에 쓰인 외부 서비스와 음원 소재 | 제작 기록에 자체 합성 효과음, ElevenLabs 생성 효과음, Google Gemini 생성 음성이 기록돼 있습니다. 외부 라이브러리나 생성 음원에 해당 이용 조건이 적용됩니다. ElevenLabs의 생성 당시 요금제는 확인하지 못했습니다. 배포 파일에는 렌더링한 음원을 넣습니다. | [ElevenLabs 공개 조건](https://elevenlabs.io/docs/help-center/legal/can-i-publish-the-content-i-generate-on-the-platform), [Gemini API 이용약관](https://ai.google.dev/gemini-api/terms) |
| 스테이지 참고 문서 | 스테이지 안내는 게임 화면과 시작 조건을 바탕으로 작성했습니다. 참고 링크가 연결되는 나무위키 문서에는 해당 사이트의 이용 조건이 적용됩니다. | [나무위키 스테이지 일람](https://namu.wiki/w/%EB%A0%88%EB%B0%8D%EC%A6%88/%EC%8A%A4%ED%85%8C%EC%9D%B4%EC%A7%80%20%EC%9D%BC%EB%9E%8C) |

ZIP의 제3자 고지에는 의존성별 라이선스 전문이 들어 있습니다. 구성요소별 소스 및 사운드 제작 기록은 소스 저장소 또는 동봉한 소스 압축 파일의 `assets/manifests/license_inventory.json`과 `crates/lemmings-game/sfx/DELIVERY_MANIFEST.csv`에서 확인할 수 있습니다.
