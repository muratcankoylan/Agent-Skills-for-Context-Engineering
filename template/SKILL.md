---
name: release-handoff
description: "Prepare a release handoff when a build changed after testing. Match each check to its revision and name what the next maintainer must verify."
---

# Hand off a build that changed after testing

Compare the artifact named in the release request with the artifact each check actually exercised. Match the build ID, revision and configuration. A passing job on the same branch can belong to an earlier build.

Report the last verified build, what changed since then, and the smallest check that can resolve the difference. Preserve any existing approval requirement.

## A green job on the wrong build

> Build B18 passed the upgrade test. B19 changes the migration and has only passed compilation. Hold B19 for the upgrade test against a copy of the prior schema. Release approval is still open.

If the test log already identifies B19 and the intended schema, cite that record and omit the rerun. A missing build ID leaves the result unverified.
