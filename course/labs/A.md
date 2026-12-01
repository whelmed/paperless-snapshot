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

## Lab A — Investigation and plan

**Lessons 2 and 3. First segment 30 minutes, second segment 35 minutes.**

### What you receive

The pinned application, the operator request, relevant source and existing tests. The command and receiver are still the original versions. The diagnostic tests express the agreed failure-reporting requirement and are expected to fail at this starting point.

### Investigation, 30 minutes

1. **Confirm the environment**, about 3 minutes. Use the common starting check and identify where project instructions apply.
2. **Ask one question that affects the design**, about 5 minutes. Consider what the operator or scheduled caller must do after one failure. Write your question before reading the policy card below, then record which part it settles and what remains open.
3. **Trace the behavior with Codex**, about 12 minutes. Start at `src/documents/management/commands/document_renamer.py`. Follow `post_save.send` into `update_filename_and_move_files` in `src/documents/signals/handlers.py`. Inspect `PaperlessCommand.track` in the base command if progress output influences your conclusion. Verify one claim by reading the actual source.
4. **Run the two checks below**, about 7 minutes. Explain the difference between their results.
5. **Record observable completion**, about 3 minutes. Name the caller, the failure signal it needs, and a state check that the signal alone cannot replace.

```bash
uv run --frozen python course_lab.py check basic
uv run --frozen python course_lab.py check failure
```

The basic check should pass. The failure group should report two failed tests and exit with status 1. Their important finding is `DID NOT RAISE`, either `CommandError` or `SystemExit`. An import error, missing dependency or failure before the command runs is a startup problem. Record it and ask for help. The two red tests establish the baseline defect for the exercise.

### Policy card for this exercise

- The caller must receive a nonzero exit status if an expected per-document rename failure occurs.
- Continue attempting the other documents after that expected failure. An unexpected exception can stop execution.
- Identify a failed document by its ID and tell the operator to verify file/database state before retrying.
- The terminal summary has the agreed form `N attempted, M failed.` It counts iterations attempted by this command and handled failed attempts. Already-correct documents still count as attempts.
- Zero reported rename failures establishes no claim about the health of every document. Verify state separately when deciding whether work completed.
- Ordinary document saves retain their existing behavior. Avoid unrelated changes to naming, storage policy or other callers.

These are supplied training requirements. They apply to the controlled collection in this exercise.

### Planning, 35 minutes

1. **Compare two places to change behavior**, about 10 minutes. Ask Codex to examine a command-only change and an explicit error-propagation contract on the receiver. Verify whether the current signal response distinguishes handled failure from success. Identify one other caller affected by changing receiver behavior.
2. **Choose a bounded route**, about 10 minutes. Describe the change, what existing behavior must hold, and why the added mechanism earns its place. You can challenge the supplied direction with evidence.
3. **Specify verification**, about 10 minutes. Predict the result for two documents when one move fails. Include stored paths and accessible bytes. Decide what a call-count assertion leaves unproved.
4. **Write your handoff**, about 5 minutes. Record the plan, the chosen check and one scope exclusion. The next lab supplies its own reviewed contract, so your file is unnecessary after lunch.

**Ready for the debrief** when you can explain a verified source claim, the caller's completion condition, your proposed boundary and a check that could expose a wrong result. No implementation is required in Lab A.


## Finishing and getting help

Assessment uses your expected outcome, the evidence you checked and the reason for your decision. You receive the same credit for verified acceptance, a necessary correction or a justified pause. Agent output can vary.

If Codex is unavailable, preserve the task and record the blocker. The trainer can supply a labelled candidate for review. If a fixture command exits 2, read its message. It usually identifies a wrong stage, candidate mismatch, repeated initialization or repeated incident run. Ask for a fresh snapshot when needed. Preserve your notes and diff before a reset.

Each environment's record is a takeaway. Shared reference packages provide continuity. You can finish a lab with a clear uncertainty and supported handoff, while identifying which live capability remains unobserved.
