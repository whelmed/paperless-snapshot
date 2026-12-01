# Lab B reference solution

This checkpoint supplies the completed command for trainer review or a labelled learner fallback. The failure-reporting group and full suite should pass.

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


## Lab B — Bounded implementation and review

**Lessons 4 and 5. Implementation 40 minutes, review 35 minutes.**

### What you receive

A fresh reference plan and a reviewed receiver contract. The command still needs reporting. The preloaded receiver accepts the optional `raise_on_error=True` keyword on the signal, attempts its existing restoration/cleanup, then raises `CannotMoveFilesException` for a handled rename failure. Existing callers using the default keep their earlier behavior. A reported failure may still require recovery. Inspect the contract in source before using it.

The implementation file is `src/documents/management/commands/document_renamer.py`. The receiver contract is supplied to keep the core implementation within this segment. If you find a reason to change it, record that finding and ask the trainer before expanding the implementation boundary.

### Implementation, 40 minutes

1. **Confirm the starter**, about 4 minutes. Run the common starting check and `check basic`. Run `check failure` and confirm the expected two red checks.
2. **Brief Codex**, about 6 minutes. Give it the policy card, the supplied receiver contract and the command boundary. Ask for the smallest complete change before implementation. Inspect the consequential decision in its proposal.
3. **Implement and inspect**, about 18 minutes. Work with Codex. Keep the agreed output contract and caller behavior. Inspect the diff, including new files. Use a focused follow-up where needed. A sound first change can proceed after verification.
4. **Run the focused check and suite**, about 8 minutes. Read the assertions in one test and explain which behavior would cause it to fail. If you identify a real gap, strengthen verification or record the additional evidence needed.
5. **Record the candidate**, about 4 minutes. Save the diff and the executed evidence in your change record.

```bash
uv run --frozen python course_lab.py check failure
uv run --frozen python course_lab.py check suite
git diff --check
git diff -- src/documents/management/commands/document_renamer.py
```

The failure group should now pass. The current reference suite has 84 cases. A passing count alone cannot settle acceptance. If a check remains red, distinguish a behavioral defect from a blocked tool or setup problem. Preserve your work and use the trainer's reference candidate for the review segment if you need it. Record which candidate you reviewed.

### Review, 35 minutes

1. **Review against the requirement**, about 10 minutes. Use Codex to focus attention. Choose one consequential claim and verify it yourself against source, a caller or observed state. Use the code-review field guide to decide how far to investigate.
2. **Inspect the evidence**, about 10 minutes. Find the assertions for partial completion and restoration failure. Explain why one could require recovery while another could permit retry. State one limit of a zero-failure summary.
3. **Make the decision**, about 10 minutes. Accept, request a specific correction, reject, or ask for the missing evidence. State what supports your verdict. Identify optional improvements separately.
4. **Prepare the handoff**, about 5 minutes. Record candidate identity, evidence, remaining uncertainty and the next supported action. A partner will read it during the debrief.

**Ready for the debrief** when another engineer can identify the candidate and your reason for accepting or holding it. A justified hold can demonstrate the required judgment. Lab C supplies a reference candidate independently of this result.


## Finishing and getting help

Assessment uses your expected outcome, the evidence you checked and the reason for your decision. You receive the same credit for verified acceptance, a necessary correction or a justified pause. Agent output can vary.

If Codex is unavailable, preserve the task and record the blocker. The trainer can supply a labelled candidate for review. If a fixture command exits 2, read its message. It usually identifies a wrong stage, candidate mismatch, repeated initialization or repeated incident run. Ask for a fresh snapshot when needed. Preserve your notes and diff before a reset.

Each environment's record is a takeaway. Shared reference packages provide continuity. You can finish a lab with a clear uncertainty and supported handoff, while identifying which live capability remains unobserved.
