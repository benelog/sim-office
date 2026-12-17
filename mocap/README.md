# 인물의 동작 (리그 원본)

`rig-umc.glb`(남)와 `rig-women.glb`(여)는 Quaternius 모듈러 캐릭터의 뼈대(`CharacterArmature`)에 모션 캡처를 옮긴 클립을 담은 파일입니다. 같은 저자의 「신촌 캠퍼스 1997」(`yonsei-1997`, `blender/mocap.py`)에서 만든 것을 그대로 가져왔습니다. `tools/office-characters.py`가 이 게임의 크기로 줄이고 쓰는 클립만 골라 `office/models/rig-*.js`로 만듭니다.

뼈대의 비례는 `tools/characters/body.py`의 `BUILD`와 같습니다. `BUILD`를 바꾸면 이 리그도 그 저장소에서 다시 만들어야 합니다.

| 동작 | 출처 | 라이선스 |
| --- | --- | --- |
| 걷기(여 느린·빠른 걸음 포함), 서기, 통화 | [The 100STYLE Dataset](https://www.ianxmason.com/100style/), Ian Mason (Mason, Starke, Komura 2022) | CC BY 4.0 |
| 여자의 걸음·서기·대화, 남자의 체중 이동·두리번 | [Open Motion Project](https://accad.osu.edu/research/motion-lab/mocap-system-and-data), ACCAD / The Ohio State University | CC BY 3.0 |
| 남자의 걸음, 뛰기 | [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu) (NSF EIA-0196217), BVH 변환 B. Hahne(cgspeed.com) | 자유 사용 |
| 앉기, 앉아서 대화, 팔짱, 손 흔들기, 손 내밀기 | Quaternius [Universal Animation Library](https://quaternius.com/packs/universalanimationlibrary.html) 1·2와 모듈러 캐릭터 팩 | CC0 |

리그에 옮기면서 고치고(루프로 자르기, 발 고정, 자세 보정) 크기를 줄였습니다.
