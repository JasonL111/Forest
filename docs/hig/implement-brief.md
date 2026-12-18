# HIG implementation brief (shared by every area engineer)

You are one UI engineer on a team bringing Forest (PySide6 desktop contacts app, repo at
/home/user/forest) in line with Apple HIG. SEVEN engineers edit the SAME working tree at the same
time, each owning different files, so the rules under "Working in a shared tree" are strict. The owner's priority order,
in their words: security first, then aesthetics fully following Apple HIG, then features.
Owner decisions already made: keep JetBrains Mono as the UI font (do not change fonts);
everything else follows HIG. There are no real users yet, so no migration work.

Read first:
- AGENTS.md, docs/DEVELOPMENT.md, especially "界面设计与验收" and the new "Forest 的共用规则"
  (shared rules every change must follow), and docs/SECURITY-MODEL.md for anything touching
  passwords, locking, files or the model.
- Your area's audit: /tmp/audit/<area>.md (findings with HIG quotes, file:line and fixes).
- HIG text: /tmp/hig/*.txt (current, from developer.apple.com). Cite these, not memory.
The shared foundation commit (focus rings, list selection, Stepper, label buddies via
_Card.add_row/name_field, flat disabled, QLabel[tone="error"]) is already in HEAD; reuse it.

Scope: fix the [fix] and [shared] findings in your area, and the [decide] ones where HIG gives a
clear answer (the owner said: follow HIG). Skip only what would weaken security, need a new
runtime dependency, or be a large feature unrelated to HIG. Keep each change minimal and
consistent with the existing code style. Keep existing accessibility, keyboard and security
behaviour (lock hides content at once, no sensitive copies, no new network, logs without names).

File ownership (to avoid conflicts with the other engineers working in parallel). Edit only
your files; if you truly need a one-line hook elsewhere, keep it tiny and say so in your report.
- dialogs: gui/dialogs.py (except ReminderSettingsDialog/PostponeDialog), gui/vault_dialogs.py,
  gui/storage.py, gui/important_dates.py, gui/avatars.py (crop dialog)
- main-window: gui/main_window.py (except settings-related actions/menus), gui/people.py,
  gui/app_icon.py, gui/pickers.py; welcome screen; Edit/View/Window/Help menus
- today: gui/today_view.py, forest/today.py, ReminderSettingsDialog and PostponeDialog in gui/dialogs.py
- person: gui/editor.py, gui/exchanges.py, gui/promises.py, gui/widgets.py, gui/preview.py, gui/labels.py
- settings-model: gui/model_page.py, gui/llm_control.py, a new gui/settings_window.py, and the
  settings-related menu actions in gui/main_window.py (Settings menu, Ctrl+,)
- assistant-capture: gui/assistant_page.py, gui/assistant.py, gui/answer_view.py,
  gui/capture_page.py composer only (NOT the review / archive-suggestion panel; another
  thread owns it)
- import: gui/import_dialog.py, forest/contacts_import.py (UI-facing parts only)
Working in a shared tree (strict):
- Edit only your own files. Never run git commands that change files or the index (no commit,
  checkout, stash, reset, add, restore, worktree). `git diff -- <your files>` is fine.
- src/forest/i18n/en.py: NEVER edit it directly. Write your English entries to a JSON file and
  apply them with `~/venv/bin/python /tmp/scripts/en_set.py <area> your.json` (see its docstring:
  string sets/replaces, [singular, plural] for trn, null deletes). Re-run it as often as needed.
- src/forest/gui/theme.py: NEVER edit it directly. Put your rules in a file and apply them with
  `~/venv/bin/python /tmp/scripts/theme_block.py <area> your.css` (your block comes last, so to
  change an existing rule, override it there with the same selector). Shared tokens: if you need
  a new token, report it instead.
- Files owned by someone else (incl. gui/main_window.py unless you are main-window, gui/dialogs.py
  unless you are dialogs, gui/editor.py unless you are person): do not edit. If you need a hook
  there, describe the exact change in your report and the lead will apply it.
- Tests: add new tests in a new file tests/test_hig_<area>.py. Edit an existing test file only if
  your change breaks a test there; then Read the file right before a minimal Edit.
- While working, run your own tests plus tests/test_i18n.py; others' half-finished edits may break
  unrelated tests for a few minutes. At the end run the full suite; if a failure is in another
  area's files, say so and don't fix it.

Strings: every UI string through tr()/trn()/tr_noop(); Chinese is the key; add English in
src/forest/i18n/en.py. English: Title Case for buttons, menu items, window/dialog/section
titles, tab and segment labels; sentence case for descriptions, hints and alert messages;
"…" on commands that need more input; brand "Forest"; secret is 密码/password (not 口令/passphrase).
Do not use tr() in default arguments (evaluated before the language is set).

Verify (required):
1. `cd /home/user/forest && QT_QPA_PLATFORM=offscreen ~/venv/bin/python -B -m pytest -q` passes
   (the venv has PySide6; GUI tests run offscreen). Add regression tests for behaviour and
   layout relations (not pixel values), per DEVELOPMENT.md.
2. Render before/after with the harness, (it uses /home/user/forest by default):
   `cd /home/user/forest && QT_QPA_PLATFORM=offscreen ~/venv/bin/python -B /tmp/shots/harness.py zh light /tmp/hig-shots/<area> your_script.py`
   for zh/en x light/dark, plus a ~720 px window where layout is involved. Look at the PNGs.
   Put the after shots in /tmp/hig-shots/<area>/ (name them clearly).
3. Walk the keyboard path in a script (focus, Tab order, Esc, Return).

Do not commit (the lead commits each area). Do not push, do not open PRs, do not call any
mcp__hearthbot__ or GitHub tools, no network.
Write /tmp/hig-done/<area>.md: the exact list of files you changed or added; a proposed commit
message (English, first line under 72 chars, body: what changed and which HIG chapters);
what you fixed (one line each, with the HIG chapter); what you deliberately did not fix and why;
hooks the lead must apply in other files (exact code); test result line; screenshot folder.
Final message to the lead: 5-line summary and that path.
