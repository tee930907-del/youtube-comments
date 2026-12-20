# youtube-comments

유튜브 영상을 검색어로 찾거나 주소로 받아 댓글을 전부 수집해 엑셀로 저장하고, 수집한 댓글을 분류·요약하는 Claude 스킬입니다.

## 설치
1. Claude Code의 스킬 폴더로 이동한 뒤 이 저장소를 받습니다. 받으면 `youtube-comments` 폴더가 생깁니다(`skills` 폴더가 없으면 먼저 만드세요).
   - 윈도우 PowerShell: `cd $env:USERPROFILE\.claude\skills` → `git clone https://github.com/tee930907-del/youtube-comments`
   - 맥·리눅스: `cd ~/.claude/skills` → `git clone https://github.com/tee930907-del/youtube-comments`
   - git이 낯설면 Claude Code에게 "이 저장소를 내 스킬 폴더에 설치해줘"라고 주소와 함께 시켜도 됩니다.
2. 파이썬 도구: `pip install yt-dlp pandas openpyxl`
3. Claude Code를 다시 열고 "이 영상 댓글 수집해줘 <주소>"처럼 말하면 됩니다.

## 파일
- `SKILL.md`: Claude가 읽는 사용 절차(검색 → 후보 확인 → 수집 → 보고 → 분석)
- `yt_comments.py`: 검색(`search`)과 댓글 수집(`collect`)을 하는 스크립트

## 확인한 것과 안 한 것 (2026-12-20)
- 확인함: 검색 3건, 영상 1개에서 댓글 30/30건을 엑셀로 저장(yt-dlp 2026.12.06).
- 확인 안 함: 댓글이 수천 개인 영상의 전량 수집, 쇼츠 주소, SKILL.md의 '분석' 단계.
