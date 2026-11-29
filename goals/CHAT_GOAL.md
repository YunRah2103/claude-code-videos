# Chat Goal Runner (v1)

A checkpoint-based protocol for ChatGPT sessions and optional scheduled tasks. This is not a native ChatGPT slash command or a continuous execution service.

## Command convention
- /goal <objective>: create or replace a goal only after any active goal is completed or explicitly cancelled. Specify acceptance tests, scope, budget, and stop conditions; begin one bounded iteration.
- /status: read this file and report verified state and blockers.
- /continue: run one bounded iteration using the saved state.
- /pause: mark paused and disable the associated scheduled task if one exists.
- /resume: mark active and re-enable or create the approved scheduled task.
- /cancel: mark cancelled and disable the associated scheduled task; preserve history.

## Iteration protocol
1. Read this file from the configured branch and check the current status. Do nothing if idle, paused, complete, cancelled, or blocked pending user action.
2. Inspect current repository state and outstanding external jobs. Do not start duplicate jobs. Check actual outputs and evidence before making claims.
3. Choose the highest priority unfinished step that fits the session and authorized scope; execute it using available tools.
4. Verify the result with relevant tests or actual output inspection. A launched job is not a finished result.
5. Save the checkpoint in this file: completed work, evidence links/commit IDs, pending run IDs, blockers, and next step. Re-read before updating to avoid clobbering concurrent changes.
6. Mark complete only if every acceptance criterion has supporting evidence. If the same blocker recurs twice, mark blocked and request user input instead of retrying blindly.
7. When complete, blocked, paused, cancelled, or the run budget is exhausted, stop progressing the goal and disable the associated scheduled task if the scheduler permits. Otherwise subsequent runs must do no work until explicitly resumed.

## Guardrails
- Work only on the authorized branch; never modify main without explicit authorization.
- Do not spend money, expose secrets, publish social posts, delete unrelated assets, or bypass service limits without appropriate user authorization. Never store credentials or sensitive personal data here.
- Default maximum 8 scheduled iterations per goal, one per hour at most; change only with user authorization. Count actual attempts, not status checks.
- Scheduled runs require a real ChatGPT scheduled task, available permissions, and platform support. This file does not start one. The model and usage accounting are not guaranteed.
- If tool access fails, record the blocker when possible and report it rather than claiming completion.
- Use one active goal at a time; manually triggered sessions must not overlap an ongoing iteration.

## Active checkpoint
```json
{
  "version": 1,
  "status": "active",
  "goal_id": "yub-intelligence-001",
  "objective": "Build a genuinely useful zero-additional-cost TikTok-first vidIQ alternative for Yub Cars.",
  "scope": {
    "repository": "YunRah2103/claude-code-videos",
    "branch": "ccr-e1faef6c-0xpkp7",
    "allowed_paths": [
      "tools/yub-intelligence/",
      "goals/CHAT_GOAL.md"
    ]
  },
  "acceptance_criteria": [
    {
      "id": "A1",
      "test": "Working local-first mobile/desktop dashboard accepts and exports real snapshots without paid API or leaking private analytics.",
      "status": "partial",
      "evidence": "Private downloadable dashboard preloaded with 15 authorized snapshots, validated using mocked DOM; real browser UI testing still outstanding."
    },
    {
      "id": "A2",
      "test": "Detect competitor outliers with age-matched baseline and measured velocity, distinguish missing metrics from zero; automated tests cover edge cases.",
      "status": "passed",
      "evidence": "17 Node assertions including breakout ratio, interval velocity, validation, missing metrics, deduplication and mock DOM."
    },
    {
      "id": "A3",
      "test": "Document and verify free permitted public trend discovery and competitor collection workflow, including actual source-backed automotive examples if accessible; no restricted scraping.",
      "status": "partial",
      "evidence": "Historical US automotive signals (#teslaroadster and #roadster) recorded from indexed Creative Center snapshot, crawled approximately 3 weeks before retrieval 29 Nov 2026; no current UK ranking or known reporting window. Manual competitor collection still needed."
    },
    {
      "id": "A4",
      "test": "Rank original automotive video opportunities from evidence with transparent scoring, hooks and production briefs; handle missing data honestly.",
      "status": "passed",
      "evidence": "Evidence-ranked original story queue with explicit scoring components and production brief, tested independent creator scoring."
    },
    {
      "id": "A5",
      "test": "Support own-account performance import (Metricool or TikTok Studio export if available), analytics kept private, recommendations based on retention and engagement.",
      "status": "partial",
      "evidence": "Private edition starts with 15 actual Metricool snapshots; watch time and completion still absent; future data refresh manual."
    },
    {
      "id": "A6",
      "test": "Deliver usable instructions and end-to-end test evidence, with no extra paid service, no changes to main, no publishing.",
      "status": "partial",
      "evidence": "README, runnable HTML and reproducible tests committed; real browser UI test blocked. No paid APIs, publishing, or main modifications."
    }
  ],
  "iteration_count": 3,
  "max_scheduled_iterations": 8,
  "scheduled_iterations_used": 0,
  "automation_id": null,
  "completed": [
    "Added tools/yub-intelligence/index.html with local storage, snapshot entry, import/export, competitor/own filters, age-matched breakout ratios, snapshot velocity and engagement metrics.",
    "Core JavaScript assertions passed for outlier ratio, velocity, deduplication and sparse sample handling; fetched committed file to verify.",
    "Implemented evidence-ranked story queue, original production briefs and Metricool import with missing data handling.",
    "Verified authorized Metricool TikTok analytics retrieval; private snapshot export supplied to user outside repository.",
    "Committed research and setup documentation and reproducible Node tests; 17 assertions passed on exact HTML source.",
    "Added research desk with dated historical US hashtag observations from TikTok Creative Center; no current UK automotive demand claim. Added idea import and combined backup/restore. Delivered private HTML edition with 15 actual snapshots embedded outside public repository; tested 21 assertions in mocked DOM, including initial data count."
  ],
  "evidence": [
    "Commit 958a812166785c9e1283bcffb5ab49a759b568e8",
    "https://github.com/YunRah2103/claude-code-videos/blob/ccr-e1faef6c-0xpkp7/tools/yub-intelligence/index.html",
    "https://ads.tiktok.com/creative/creativeCenter/trends?region=GB",
    "https://developers.tiktok.com/products/research-api/",
    "5f590ea9d3e67c0f782a0bd3f5f4fb512db9bc5d",
    "9c1a8ed7552da9138390e530ce6de231cc2adffa",
    "7036d92864d8d62bdf8fd71f15e8da2a83426f2f",
    "6f07d8b50336cfb9f84d362d01b102809da73dae",
    "7a5d295bd75845c51ff664e3858b290b157182bc",
    "https://ads.tiktok.com/creative/creativeCenter/trends?level=0"
  ],
  "pending_jobs": [],
  "blockers": [
    "No verified unrestricted free TikTok competitor feed; manual public snapshots remain necessary.",
    "Authorized own-account analytics returned null watch time/completion; do not infer them.",
    "Chromium navigation blocked by administrator; true browser testing requires supported environment or user testing.",
    "Public repo: no private analytics or credentials."
  ],
  "next_step": "Review actual current automotive sources if accessible; implement explicit source observation dates, timezone-safe imports and improved usability. Real browser UI test requires supported environment. No fake trends or paid APIs. Stop if blocked.",
  "last_updated_utc": "2026-11-29",
  "scheduler": {
    "title": "Yub Intelligence Goal",
    "status": "scheduled",
    "first_run_utc": "2026-11-29T21:50:23Z",
    "frequency": "hourly",
    "max_occurrences": 8,
    "note": "Automation identifier intentionally omitted from public repository; manage via ChatGPT tasks."
  }
}
```

## Scheduled task prompt template
Read `goals/CHAT_GOAL.md` in `YunRah2103/claude-code-videos` on branch `ccr-e1faef6c-0xpkp7`. Follow the iteration protocol and guardrails for the active goal. If idle, paused, blocked, complete, or cancelled, do not execute changes. Verify and checkpoint each bounded iteration. Do not claim a goal is complete unless all acceptance criteria pass. Report meaningful progress or blockers and stop at the configured run budget. Do not publish or spend money.
