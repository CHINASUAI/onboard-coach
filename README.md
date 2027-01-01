# Onboard Coach 0.5.0

Episode one features Rick on managing multiple AI assistants and Xu Quan on building an AI-native team for international business. Open either talk for slides, a timestamped replay and exercises.

The home screen includes a Delivery Review exercise for clarifying a brief, checking evidence against the agreed requirements, and drafting a review receipt.

Open the Roundtable library on the home screen. Browse by episode, or filter and search by question. Lessons include steps, acceptance criteria, source context, and an optional editable practice draft. Each episode can supply its own replay video URL. A lesson shows a timestamped replay only when its episode has a video URL and the lesson has a verified timestamp.

Search for “圆桌” in the Chinese sidebar to practice parallel delegation, handoffs, client access checks, and recovering stalled work.

[中文说明](README.zh-CN.md)

Open Apps → Plugin pages → Onboard Coach in Mira’s right rail. Use **?** for the quick guide. Start with an editable beginner prompt, look up 30 answers and exercises or try a sample project in one of seven industries. Practice handoffs, reviews and rework locally. Copy anything you need before closing or reloading.

**First question.** The beginner route tries to copy a starter when your plugin draft is empty. Paste it into the conversation you choose. If clipboard access fails, copy the selected text manually. The page never edits the current composer. **Confirm send** is the only action that calls `session:prompt`. It submits a teaching request in the bound work session and may use model credits. Check the conversation before retrying a missing receipt.

**Optional desktop starter.** On your own Windows desktop with Mira running, open `helper/start.cmd` for a new unsent work session or `helper/arm.cmd` to arm the beginner button for 90 seconds. Node 22 alternatives are `node helper/once.mjs --now` and `node helper/once.mjs --arm`. For a live development mount named onboard-coach-030 use `--dev` instead of `--arm`. The helper opens a fixed question via pane.prompt, then exits. The plugin exchanges only a request ID, expiry and acknowledgment via plugin storage. No draft content is stored there. No service or login startup is installed. Web users can copy and paste.

**Development.** Run `mirasim-publish plugin check .` and `python -X utf8 测试/coach.py` with Playwright and Edge or Chromium. For the optional desktop check, mount onboard-coach-030 and run `python -X utf8 测试/desktop.py --open-one-draft`. This opens one unsent draft on the actual desktop using a browser harness with the host-provided HTML and real storage calls.

License: MIT

## Installed package checks

Keep a single active copy. A development mount only previews the page. Disable the older copy and unmount the preview before testing a local installation. Reopen the panel and start a fresh session to use the installed skill.

On Windows run python -B -X utf8 测试/installed.py from the candidate tree to compare the enabled page, skill, references and helper with the source. The optional desktop test accepts --open-one-draft --installed for a single unsent draft. Run node --test 测试/route.test.mjs for desktop routing checks.
