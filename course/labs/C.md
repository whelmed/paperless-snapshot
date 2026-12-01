# Student lab guide

Draft 1, refined during the second code rehearsal on 1 December 2026

## The working problem

An operator changes the naming scheme for a small document collection and runs the renamer. A scheduled caller needs to recognize an incomplete attempt before starting follow-on work. Your task is to investigate that need, implement bounded command reporting, and verify the resulting document state after an incident.

You will use three independent Paperless environments. Each starts with the reference information needed for that stage. Work from the supplied checkout root. Record your decisions in `course_record.md` in that environment. Exporting it is optional and is unnecessary for starting the next lab.

The collection and storage are synthetic. Installation, dependencies, fixtures and project instructions are supplied. Ask the trainer for the correct snapshot if startup fails. Read the exact command result before asking Codex to repair anything.

## Your common starting check

In each new environment, run these commands separately.

```bash
pwd
git status --short
uv run --frozen python course_lab.py status
```

The status identifies Lab A, B or C, the pinned upstream revision, the local snapshot revision and the two relevant source-file hashes. The supplied starter has a clean tracked working tree. Confirm the lab matches your lesson. Inspect `AGENTS.md` and the task boundaries below. If the environment identity differs, pause and ask for the intended snapshot.

Use Codex to investigate, propose, implement or review where the step calls for it. Verify a consequential claim independently by reading its source or checking state. Keep a sound proposal when the evidence supports it. For mixed output, identify what you retain and what needs correction. You can redirect or stop work when it leaves the agreed boundary.

Use one short record throughout your lab.

```text
Candidate or snapshot reviewed
Intended outcome and relevant constraint
Verified fact, with source or observation
Question or remaining uncertainty
Check run, result and what it establishes
Decision, rationale and next action
```

### Policy card for this exercise

- The caller must receive a nonzero exit status if an expected per-document rename failure occurs.
- Continue attempting the other documents after that expected failure. An unexpected exception can stop execution.
- Identify a failed document by its ID and tell the operator to verify file/database state before retrying.
- The terminal summary has the agreed form `N attempted, M failed.` It counts iterations attempted by this command and handled failed attempts. Already-correct documents still count as attempts.
- Zero reported rename failures establishes no claim about the health of every document. Verify state separately when deciding whether work completed.
- Ordinary document saves retain their existing behavior. Avoid unrelated changes to naming, storage policy or other callers.

These are supplied training requirements. They apply to the controlled collection in this exercise.


## Lab C — Local release and operational response

**Lesson 6. Operations 40 minutes.**

### What you receive

A fresh reference candidate and a release manifest, plus a persistent disposable database/media fixture. The fixture has three synthetic documents with originals, archives and thumbnails. The wrapper runs the real Django management command in a separate process. A controlled storage incident occurs during the first batch. Subsequent retry uses normal storage behavior.

The fixture commands skip Django's global system checks because they exercise this local management path. The exercise's candidate check compares the two changed source files with their reference hashes. This is the defined release check for the lab.

### First trial and incident, 15 minutes

1. Use the common starting check, then run these steps separately. `preflight` should report `candidate_matches: true`. Initialize only once. Inspection should show three accessible originals and archives. The initial health check should return `[]` and exit 0.

```bash
uv run --frozen python course_lab.py ops preflight
uv run --frozen python course_lab.py ops init
uv run --frozen python course_lab.py ops inspect
uv run --frozen python course_lab.py ops check
```

2. Record the candidate identity and your prediction. Decide whether the controlled trial may proceed. If the candidate differs or the starting data is unhealthy, hold and ask for the correct snapshot.
3. Run the first batch, then inspect its result. The injected incident should make the batch exit 1. That is evidence to investigate. The wrapper permits this incident run once.

```bash
uv run --frozen python course_lab.py ops run
uv run --frozen python course_lab.py ops inspect
uv run --frozen python course_lab.py ops check
```

### Investigation and response, 20 minutes

4. Ask Codex for a hypothesis using the observed records and file listing. Verify its key claim. Identify which stored path lacks a file and whether a file with the expected checksum exists at the intended destination. Record the original/archive state for the affected document. The health-check exit is 1 when it finds an error.
5. Inspect the existing receiver's already-moved-file logic. A useful source search is shown below. Decide whether the documented retry route fits the observed state, or whether you should hold or escalate.

```bash
rg -n '_path_matches_checksum|original_already_moved' src/documents/signals/handlers.py
```

6. A retry is supported in this fixture when the stored original is absent, its intended destination has the expected checksum, the archive remains accessible, and the synthetic storage fault has ended. Record those observations before running the retry. If they differ, hold and state the missing evidence.

```bash
uv run --frozen python course_lab.py ops retry
uv run --frozen python course_lab.py ops inspect
uv run --frozen python course_lab.py ops check
```

7. After a supported retry, verify stored paths, accessible files and unchanged checksums for all three documents. The final health check should return `[]` and exit 0. Reconcile these observations with the command's summary.

### Handoff, 5 minutes

8. Record your decision and actual final state. Add one bounded follow-up, operating-note clarification or verification improvement justified by the incident. Give its completion condition. If you held the operation, record why and what observation would permit the next action.

**Ready for the debrief** when a partner can use your record to identify the supported next action and its decisive evidence. Explain why reverting source code alone would not reconcile a moved file and an old database path.


## Finishing and getting help

Assessment uses your expected outcome, the evidence you checked and the reason for your decision. You receive the same credit for verified acceptance, a necessary correction or a justified pause. Agent output can vary.

If Codex is unavailable, preserve the task and record the blocker. The trainer can supply a labelled candidate for review. If a fixture command exits 2, read its message. It usually identifies a wrong stage, candidate mismatch, repeated initialization or repeated incident run. Ask for a fresh snapshot when needed. Preserve your notes and diff before a reset.

Each environment's record is a takeaway. Shared reference packages provide continuity. You can finish a lab with a clear uncertainty and supported handoff, while identifying which live capability remains unobserved.
