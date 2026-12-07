# Development process

Make changes that people can understand, verify, operate and maintain. Explain mechanisms plainly: inputs, outputs, state, callers, failure behavior and recovery.

Use the steps appropriate to the change. Small, well-understood edits can use a concise combined record. Substantive changes should preserve the reasoning and evidence needed by subsequent steps. Do not create documents that have no useful consumer.

## Engineering records

Keep change-specific records under `docs/changes/<change-id>/`, using the ticket identifier when available.

Useful record roles include:

- `analysis.md`: the problem, verified findings, assumptions and unresolved questions.
- `plan.md`: the selected approach, rationale, scope and completion conditions.
- `evidence.md`: executed checks, observations, limitations and readiness decisions.
- `operations.md`: operating observations, incident diagnosis, recovery decisions and outcomes.

These names are conventions. Combine or adapt records where that improves clarity. Link related records instead of duplicating their contents.

Store useful supporting output under the change directory's `evidence/` subdirectory. Keep credentials, private document contents and irrelevant terminal output out of records.

## 1. Investigate

Read applicable project guidance, inspect the working tree and trace the affected behavior through its real callers.

Establish:

- The consumer and the decision they need to make.
- The required outcome and existing behavior that must remain.
- Relevant inputs, persistent state, configuration and failure boundaries.
- What source, tests and observed behavior actually establish.
- Material assumptions, unknowns and policy questions.

For substantive work, write the findings to `analysis.md`. Identify the source revision and relevant working-tree changes. Distinguish verified observations from assumptions.

Do not implement a change when the requested scope is investigation.

## 2. Design and plan

Read the analysis and check that its source-dependent claims still apply.

Compare materially different approaches when the decision warrants it. Consider existing mechanisms, affected callers, compatibility, failure behavior, persistent effects and lifetime maintenance cost. Check assumptions shared by the alternatives.

Record the selected approach in `plan.md`, including:

- The outcome and explicit scope.
- The mechanism and reason for choosing it.
- Important alternatives and tradeoffs.
- Implementation steps.
- Observable completion conditions and relevant verification.
- Operating, rollout and recovery considerations where applicable.

Link the analysis. Mark resolved questions there without copying the plan into it. Keep proposals distinct from decisions actually made.

## 3. Establish verification

Read the plan before designing checks.

Establish the relevant baseline. For a defect, reproduce the missing behavior before changing production code where feasible. Distinguish a behavioral failure from a setup, import or dependency failure.

Use ordinary project tests and fixtures. When a claim concerns files or database state, inspect those effects. Isolate a fault without replacing the behavior being verified with mocks.

Record the command, actual result, source state and interpretation in `evidence.md`. Retain useful failing evidence for comparison with the candidate.

Never invent execution results. Mark checks as passed, failed, blocked or unexecuted.

## 4. Implement

Implement the selected plan within the authorized scope.

- Preserve unrelated behavior and other people's working-tree changes.
- Reuse suitable existing mechanisms before introducing new abstractions or dependencies.
- Keep responsibilities and failure contracts explicit.
- Preserve meaningful assertions.
- Write comments that explain rationale or constraints the code cannot show.

If implementation reveals a false assumption or requires a consequential design change, update the analysis or plan with the finding and rationale. Do not silently change the requirement to match the implementation.

## 5. Verify and review

Read the plan and evidence, then inspect the actual candidate, including new and untracked files.

Run checks appropriate to the change. Use the configured runtime and an unprivileged account for permission-sensitive tests.

For focused verification, use native commands such as:

    uv run --frozen python -m pytest -o addopts= <relevant-test-paths> -q
    uv run --frozen ruff check --no-fix <changed-python-files>
    git diff --check
    git status --short
    git diff

The Ruff configuration permits automatic fixes; use `--no-fix` when the purpose is observation.

Evaluate the assertions and resulting behavior, not only the passing count. Follow a consequential claim through a real caller or persistent effect. Widen review when another consumer, trust boundary or recovery obligation is discovered.

Update `evidence.md` with:

- The candidate identity and executed checks.
- Observed results and their limits.
- Required corrections, separately from optional improvements.
- The readiness recommendation and any actual human decision.

Do not represent an agent recommendation as human approval.

## 6. Operate and recover

Read the relevant plan and readiness evidence before acting on persistent state. Confirm that they apply to the source and configuration being operated.

Where useful, fingerprint the relevant source, tests, configuration, analysis and plan. A changed input requires reassessment; do not silently refresh a fingerprint while retaining approval for different inputs.

For a consequential operation, use `operations.md` to preserve:

- Candidate identity and relevant non-secret configuration.
- Initial observations.
- What was executed and what changed.
- Failure evidence, diagnosis and remaining uncertainty.
- The selected response and its preconditions.
- Actual recovery results and remaining work.

Retain initial and failed-state observations when adding recovered-state evidence. A reassuring final result must not erase how the system reached it.

Distinguish process completion, command outcome and actual user-visible state. Code rollback does not automatically reverse filesystem or database effects. Verify recovery against the affected state and identities.

## 7. Close the change

Reconcile the implementation, plan, verification and operating findings.

Record what was achieved, what remains uncertain and the next supported action. Update affected product documentation. Preserve enough rationale and evidence for another engineer to continue without the conversation.

Engineering records may be versioned with the resulting code. Keep their claims tied to the source and observations they describe.

Do not push or pull. Repository synchronization is handled by the maintainer.