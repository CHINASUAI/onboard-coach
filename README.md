# Onboard Coach

A beginner's coach for [Mira](https://mira.pro), in plain words.

## What it adds

- **Agent skill `onboard-coach`**: when you ask any agent in Mira "how do I use Mira…" (DMs vs. channels, threads, Mira Bot vs. assistants, delegating work, work items and goals, "Needs your answer", archive, where to put rules, credits, phone), it answers first, gives a business example, then 2–4 steps you can follow and how to tell it worked. One question at a time, no jargon.
- **Session-side page "Onboard Coach"**: quick answers to eight common questions, a box to ask the agent next to you, and an optional 3-day practice path.

## How to use

1. Install from the Mira plugin market.
2. Ask in any session, e.g. "Teach me: should I use a DM or a channel for a long-running project?"
3. Or open **Onboard Coach** from the right rail (Apps › plugin pages) beside a work session; tap a question, or type yours and click the button to hand it to the agent beside you.

## Permissions

- `session:prompt` — only used when you click a button, to send your question (through the prompt templates in `plugin.json`) to the session the page is opened beside. The page reads nothing else, stores nothing and uses no network.

## Notes

- Knowledge was compiled in December 2026 from the official docs at mira.pro/docs. Mira changes fast; when the docs or your screen differ, they win.
- It teaches only. It never changes your settings, files or assistants.

License: MIT
