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
  "status": "idle",
  "goal_id": null,
  "objective": null,
  "scope": {
    "repository": "YunRah2103/claude-code-videos",
    "branch": "ccr-e1faef6c-0xpkp7"
  },
  "acceptance_criteria": [],
  "iteration_count": 0,
  "max_scheduled_iterations": 8,
  "scheduled_iterations_used": 0,
  "automation_id": null,
  "completed": [],
  "evidence": [],
  "pending_jobs": [],
  "blockers": [],
  "next_step": null,
  "last_updated_utc": null
}
```

## Scheduled task prompt template
Read `goals/CHAT_GOAL.md` in `YunRah2103/claude-code-videos` on branch `ccr-e1faef6c-0xpkp7`. Follow the iteration protocol and guardrails for the active goal. If idle, paused, blocked, complete, or cancelled, do not execute changes. Verify and checkpoint each bounded iteration. Do not claim a goal is complete unless all acceptance criteria pass. Report meaningful progress or blockers and stop at the configured run budget. Do not publish or spend money.
