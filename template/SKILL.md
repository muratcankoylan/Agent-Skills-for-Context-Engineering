---
name: release-handoff
description: "Prepare a release handoff when a build changed after testing. Match each check to its revision and name what the next maintainer must verify."
---

# Hand off a build that changed after testing

Match the build in the release request to the artifact each job tested. Compare the revision, artifact digest and configuration, including the starting schema for upgrade tests. A green job on the same branch may cover an earlier build.

List the checks that still apply, the first unsupported claim and the smallest check that can settle it. Preserve the original test evidence. If the job recorded no artifact identity, leave the match unresolved. Keep approval separate from test status.

## An upgrade test passed before a migration changed

Build B18 passed an upgrade from schema 6. B19 changed the migration and passed compilation. The release request names B19 and supports upgrades from schema 6.

> Hold B19. The upgrade result covers B18. Test B19 against a copy of schema 6 and compare the migrated rows with the expected records. Keep the compilation result. Release approval remains open.

If an existing job names B19's digest and shows the expected migrated rows from schema 6, attach its record and clear the test hold. A clean install on B19 still leaves the upgrade path untested.
