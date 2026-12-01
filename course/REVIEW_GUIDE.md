# Evaluating code changes

A field guide for engineers reviewing a diff, with or without Codex

**Who could observe a difference, what outcome do they rely on, and what evidence would let you approve this change?** Use those questions to set the depth of review. A one-line exit-code change can alter the behavior of every scheduled caller. A large mechanical rename can be straightforward once you have accounted for external references.

## At the diff

1. **State the intended outcome in the consumer’s terms.** Name the person or system that depends on the behavior. Write down what they should observe and one existing behavior they must still be able to rely on. If the expected result is unclear, identify who owns that decision. This gives you an expectation independent of the author and the tests they wrote.
2. **Follow the change through one real path.** Start at the normal entry point. Read the changed code and tests, then inspect a caller and the state or output it consumes. Include configuration, dependencies, generated files, or deployment changes when they affect that path. Ask why the change belongs here. Look for an existing mechanism before accepting a new abstraction, service, or layer that someone will have to maintain.
3. **Try to disprove the most consequential claim.** Predict what you should see, then choose a check that could reveal the wrong behavior. For a bug fix, reproduce the reported failure on the baseline where feasible and run the same check on the candidate. Read the assertion. A mock can make a storage error repeatable while the test still inspects the resulting file and database state. Replacing both the write and the state check with mocks leaves the persistence claim open.
4. **Make the decision another engineer needs.** Say what you verified, what remains uncertain, and what follows. Accept a sound change. For a mixed change, identify the part worth keeping and the specific correction needed before merge. Reject an approach when evidence shows it cannot meet the requirement. If information is missing, ask for the observation or policy decision that would settle it. Label optional improvements separately so the author knows what blocks approval.

For a close reading of Python code, follow the values and resources. Where is the input validated? What can the caller learn from the return value or exception? Who closes an opened resource if a later step raises? A function that returns `None` for both “no row found” and “connection failed” has made a policy decision for every caller. Read one caller before proposing a fix. It will tell you whether that distinction matters and where it should be handled.

## Scale the review by consequence

| Reach of the change | Where to spend review effort | Example of sufficient evidence for the stated claim |
| --- | --- | --- |
| **Small, contained change** | Inspect the complete diff and its immediate consumer. Check boundary cases relevant to the edit. | For a correction to an interactive help message, run the command and inspect the rendered text. Confirm its flags and behavior still match the instructions. If automation consumes that text, widen the review. |
| **Shared behavior or persistent state** | Trace callers, check prior behavior, and follow one realistic failure through each affected boundary. Ask what happens on retry. | Before accepting a change to batch status, inspect how an operator or scheduled caller consumes it. Run a small fixture with one completed item and one failure. Compare the reported outcome with the files and records actually present. |
| **Large or independently deployed change** | Sketch the parts that deploy separately, what each reads and writes, and who owns them. Review in slices with explicit contracts. Then review their combined behavior, including the period when old and new versions coexist. | For a proposed storage-layout migration, show how an old reader, a new writer, existing records and an in-flight job behave during rollout. Interrupt a representative migration and exercise the supported recovery. Agree on an owner and an observable stop condition before expanding the rollout. |

Widen the review whenever you discover another consumer, trust boundary or irreversible effect. For a large diff, separate mechanical edits from behavioral decisions where practical. Start with the changed contract and one end-to-end path so that splitting the review into smaller pieces preserves sight of the whole.

## Questions to use when the change reaches beyond the diff

| When the change affects… | Ask… |
| --- | --- |
| **Design and maintainability** | Can a future maintainer explain the decision and change it in one coherent place? Who owns resource creation and cleanup? Does a comment capture a constraint or rationale the code cannot show? |
| **Contracts and data** | Who relies on the old return value, error, schema, path, ordering, or default? What happens to existing data, duplicate requests, concurrent work, or a batch that stops halfway? Which invariant must hold after recovery? |
| **Permissions, privacy or dependencies** | Who gains access to what? Which data leaves the system through prompts, logs or tools? If a package is added, verify the named package and API, the need it serves, and what comes with it. |
| **Infrastructure, performance or cost** | What changes at realistic volume? Check queries per item, repeated writes, memory, disk, queue growth or timeouts where they matter. Use a representative measurement when the decision depends on capacity. |
| **Deployment and operation** | Which version and configuration are running? Which signal shows the user’s outcome? What would make the operator pause? Describe separately how to revert code and how to reconcile writes or other effects that have already occurred. |

## Worked review for the Paperless classroom scenario

Suppose the **exercise policy** permits a batch to continue after a recoverable rename failure and requires the operator to see how many renames completed. A candidate increments its completion counter after each attempted item. Its test verifies two handler calls. The supplied fixture shows document A opens at its new path and document B was restored to its original path after a failed move.

**Example review comment.** “Keep the continuation behavior. Both documents were attempted, but only A was renamed. The report says ‘2 completed,’ which could lead the operator to leave B unresolved. Count completed outcomes and expose B’s failure. Please rerun this fixture and show the report alongside both stored paths and accessible files.”

**Example acceptance.** “On this candidate the run reports one completion and identifies B for follow-up. I opened A at the new path and B at the restored path, and each record agrees. That satisfies the agreed behavior for this failure. I accept the reporting change.” A failure during restoration would need its own evidence if the change also promises to handle it.

A proposal to fix the command’s summary and a proposal to change the shared save handler deserve different review scopes. For the command, inspect the result it can actually obtain. For the handler, identify the other callers and the behavior they rely on before accepting a new failure contract. Either approach may be sound depending on what that investigation establishes.

## Using Codex during review

Give Codex a specific investigation, for example, “Find callers that interpret this return value. Show the caller and the decision it makes.” Inspect a consequential reference yourself. A patch, its generated tests, and the review summary can all encode the same mistaken assumption. Evidence from a real caller, an independently stated requirement, or observed state helps expose it.

In the lab, use one entry in the existing change record. Identify the **candidate reviewed**, the **expected behavior**, your **observation and its limits**, and your **decision and next action**. Distinguish checks that passed, failed, were blocked, or never ran. The same standard applies to a sound first proposal and to one that required several corrections.
