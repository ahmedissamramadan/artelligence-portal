# Artelligence Super App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transform `artelligence-portal` into a mobile-first PWA Super App with a self-updating daily morning news brief, a quick command center, and a continuous improvement feedback loop.

**Architecture:** Static HTML/CSS/JS PWA hosted on GitHub Pages (`artelligence-portal`), reading structured daily intelligence from `data/morning-brief.json`. A Python/Node updater script + GitHub Actions daily morning cron fetches external AI/tech/market updates, filters and summarizes them, and commits `data/morning-brief.json` automatically, while optionally sending a Telegram morning alert.

**Tech Stack:** HTML5, CSS3, Vanilla JS (PWA: `manifest.json`, `sw.js`), JSON data store (`data/morning-brief.json`), Python 3 (for the morning brief generator script), GitHub Actions (daily cron).

**Spec:** `/Users/ahmedissamramadan/.gemini/antigravity/brain/f8f0d4ae-1c74-4924-a32c-e694635779c1/artelligence_super_app_design.md`

## Global Constraints
- Zero em dash (`—`) in any UI copy, docs, or generated content.
- Keep `artelligence-portal` working as a static site on GitHub Pages without requiring a complex build step.
- Mobile-first, RTL-friendly Arabic/English support, fast load time.

## Review Focus
- Offline or failed fetch of `data/morning-brief.json` must show a graceful fallback state instead of a blank screen.
- Service Worker (`sw.js`) must use network-first for `data/morning-brief.json` so morning updates appear immediately, and cache-first for static assets.
- LocalStorage state (saved ideas, feedback ratings) must not crash if `localStorage` is unavailable or corrupted.
- Daily GitHub Action must handle empty or failed RSS/API fetches gracefully without overwriting `data/morning-brief.json` with broken JSON.

---

### Task 1: PWA Foundation (`manifest.json` & `sw.js`)
**Files:**
- Create: `manifest.json`
- Create: `sw.js`
- Create: `data/morning-brief.json` (initial seed data)

- [ ] **Step 1:** Create `manifest.json` with app name `Artelligence`, `display: "standalone"`, theme colors, and icon references.
- [ ] **Step 2:** Create `sw.js` with network-first strategy for `data/morning-brief.json` and cache-first for static assets.
- [ ] **Step 3:** Create `data/morning-brief.json` with valid initial schema (`date`, `summary`, `items[]` with `id`, `title`, `category`, `impact`, `url`).
- [ ] **Step 4:** Verify `manifest.json` and `data/morning-brief.json` are valid JSON.

### Task 2: Mobile-First Super App UI (3-Tab Hub)
**Files:**
- Modify: `index.html`

- [ ] **Step 1:** Link `manifest.json` and register `sw.js` in `index.html`.
- [ ] **Step 2:** Add a clean bottom navigation bar for mobile with 3 tabs:
  1. **النشرة الصباحية (Morning Brief)**: renders `data/morning-brief.json` with category badges and feedback buttons (مهم / حفظ).
  2. **مركز الأوامر (Command Center)**: quick-capture input for ideas/tasks saved to `localStorage`, plus quick action links.
  3. **المنظومة (Ecosystem)**: cards linking to `artelligence-brief`, `artelligence-academy`, and other Artelligence tools.
- [ ] **Step 3:** Test locally by serving `artelligence-portal` and verifying all 3 tabs, JSON loading, and `localStorage` persistence.

### Task 3: Self-Updating Morning Brief Engine & Daily Cron
**Files:**
- Create: `scripts/update_brief.py`
- Create: `.github/workflows/daily-morning-brief.yml`

- [ ] **Step 1:** Write `scripts/update_brief.py` to fetch top AI/tech/startup RSS feeds (e.g., Hacker News, TechCrunch AI,arXiv/HuggingFace) using standard library `urllib` + `xml.etree.ElementTree`, deduplicate, and write `data/morning-brief.json`.
- [ ] **Step 2:** Run `python3 scripts/update_brief.py` locally and verify `data/morning-brief.json` is updated cleanly.
- [ ] **Step 3:** Create `.github/workflows/daily-morning-brief.yml` scheduled at `0 5 * * *` (07:00 AM Cairo time) to run `scripts/update_brief.py` and commit/push `data/morning-brief.json` if changed.
