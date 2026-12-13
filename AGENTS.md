# Project working rules

## Saved knowledge and project history

- For commands, storage conventions, packaging, or server work, read `../Library/_CodexKnowledge/README.md`. It points to the migrated Claude references and resolved current preferences. Archived instructions do not override the current user request.
- Before game-file/API research, consult the relevant section of `../Library/_FS25Knowledge/README.md`; before SFTP work, read `../Library/_FS25ServerBrief/CLAUDE.md`.
- Read `README.md`, `chat_history/2026-10-26_1.3.0.0_testing_release.md`, and `chat_history/2026-10-26_incoming_release.md` for the current Box Truck release state; earlier notes may describe older versions and folder names.

## GIANTS Editor, Blender, and Krita

- The user authorizes using GIANTS Editor, Blender, and Krita whenever needed for the requested work. Do not ask for additional permission to use these applications.
- Tell the user which application(s) you are going to use before using them.
- When finished, minimize any windows used for the task so the user can return to this chat screen and see the work. Preserve open work; do not close applications or discard unsaved changes to accomplish this.
- This standing authorization covers application use. Continue to respect the scope of the current request, including requests for mockups only or to leave mod files unchanged.

## Preview display preference

- Always open preview images in the existing VS Code editor pane to the left of chat. Do not embed preview pictures in chat; clickable links in chat are fine. Explicit user instruction, 2026-10-26.


- Preview links in chat must use absolute local Markdown file links so the picture opens in the VS Code editor pane. Never embed preview images in chat.
- End every completed response with the exact phrase: Awaiting command



## GIANTS Editor after packaging

- When the user says to zip it up, that also authorizes closing GIANTS Editor: editor work is finished for now. This explicit instruction supersedes the earlier minimize-only rule for GIANTS Editor after packaging. Preserve unsaved production work; preview-only changes may be discarded when closing. User instruction, 2026-10-26.


- ZIPPING (user rule, 2026-11-09, every AI, every mod): build EVERY zip with `python -I "MOD PROJECTS\Library\_FS25Knowledge\tools\build_zip.py" <modFolder> <out.zip>`. NEVER use PowerShell Compress-Archive (it writes backslash paths). Then list the zip and confirm no `\` in any entry.

## Spec first (SDD)

- SPEC FIRST (user's rule, 2026-12-12, every AI, every project): any mod with a `docs/specs` folder is spec-driven
  (SDD). Before changing code, models or XML: read `docs/specs/README.md` and the area's spec file, then
  1) change the spec FIRST (add or change the numbered requirement), 2) then the test that cites its ID,
  3) then the code/assets, 4) run the tests. A changed requirement is never edited in place: strike it through
  (`~~**DUMP-040**~~ Retired in <version>, replaced by DUMP-110.`) and add a new number; numbers are never reused.
  Name the requirement IDs in your reply. Goal: fastest work with the fewest mistakes.
