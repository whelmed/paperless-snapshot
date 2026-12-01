# AI SDLC course repository

One independent source repository supplies all three fresh lab environments. Select the named snapshot before building the environment and use its LAB.md as the student instructions.

| Starting point | Snapshot tag | Included implementation |
| --- | --- | --- |
| Lab A | lab-a-start | Original command and receiver, course investigation checks |
| Lab B | lab-b-start | Reviewed receiver contract, command reporting left for students |
| Lab B reference solution | lab-b-solution | Completed command reporting with Lab B identity |
| Lab C | lab-c-start | Reference candidate and persistent operations fixture |

## Building each environment

Clone this repository from your own source host or from this extracted local repository. Each environment uses a fresh clone. Select one starting point, then provision the locked dependencies in the prepared Python image.

```bash
git checkout --detach lab-a-start
uv sync --frozen --group testing
uv run --frozen python course_lab.py status
```

Substitute lab-b-start or lab-c-start for the other environments. No fetch from the original application repository or application patch step is needed. Student instructions are in LAB.md. Common reference copies for customization are in course/labs/A.md, B.md and C.md. Adapt LAB.md in each selected image. The course_snapshot.json manifest records lab identity and candidate source hashes.

The Python runtime and dependencies belong in the prebuilt environment. The repository includes the full source and uv.lock. Installed packages and mutable fixture databases are generated during environment preparation. Creating the image still needs your platform's normal runtime and system prerequisites.

## Student work

The learner record template is course/RECORD_TEMPLATE.md. Students write course_record.md. Reference snapshots carry the information needed across fresh environments. Lab C initializes its own synthetic SQLite database and media tree with the documented ops init command. Run it once. The expected incident, retry and completion checks appear in LAB.md.

The named test runner uses the repository's source, real Django models and temporary files. The operations runner persists state between separate command processes. Expected red checks in A and B are part of the exercise. The completed reference passes 84 focused cases. Platform timing and learner timing require a representative pilot.

## Repository maintenance

The default main branch is the Lab A starting point. Branches snapshots/lab-a, snapshots/lab-b, snapshots/lab-b-solution and snapshots/lab-c provide editable names for each checkpoint. Tags pin this first delivery. Create a new branch from the selected snapshot for future customization.

The archive includes the complete local .git directory, all objects and snapshot refs. It has independent history and no configured remote. The original source revision is recorded in course/PROVENANCE.md. Application license and notices remain in the source tree. Original publishing workflows are archived under course/upstream-reference/github-workflows.
