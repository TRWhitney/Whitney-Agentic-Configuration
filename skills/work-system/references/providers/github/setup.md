# GitHub tracking

Identify the destination repository from my request and the Git remote. Check access to its
issues. For a project without a Git checkout, initialize the repository and rerun this command
first. For a new project, save this at the settings path printed above, then resume the
workflow:

```json
{"tracker": "github", "repository": "OWNER/REPO"}
```

Add `project_url` when I select a Projects board and check access to that board.

Optional merge policy (`"merge_policy"`): set `"manual"` (default; leave merging to me unless I
explicitly instruct merging) or `"when-ready"` (merge once readiness holds on the exact current
head SHA). Set a cross-agent user default or a repo-keyed override in
`${XDG_CONFIG_HOME:-~/.config}/work-system/settings.json` (or `WORK_SYSTEM_SETTINGS`) via
`navigate.py settings set-merge-policy <manual|when-ready> [--repo]`. Legacy local checkout
overrides in `.git/work-system.json` are still honored. Explicit instructions for a PR always take
precedence.

If repository tracking records remain, complete the conversion below, even if GitHub is already
selected.

# Convert local work to GitHub

Keep each source until its destination content and links have been checked.

1. List existing efforts and their agreed sources. Identify planning maps, research, and
   prototype notes to place in repository documentation. Follow its existing layout, or use
   `docs/planning/`, `docs/research/`, and `docs/prototypes/`. Keep documentation already there
   in place.
2. Save source IDs, content hashes, destination paths or URLs, and progress in
   `work-system-conversion.json` beside the settings file in Git metadata. Move any existing
   conversion progress record there and reuse its progress. Give tracking records hidden
   issue-body markers with their source IDs so an interrupted creation can be checked.
3. Copy misplaced docs to their destinations and update links. Match tracking source IDs against
   open and closed GitHub issues. Publish the spec and effort status (including `Continuation`)
   in the parent issue, consolidating research and planning into one issue per distinct feature
   and publishing implementation tickets for logical units of work (multiple question or decision
   records may share one feature issue). Reuse matches, save URLs, check uncertain responses and
   duplicates before creating issues, keep key decisions, blockers, and source links, sync native
   issue states, and link repo docs instead of copying them.
4. Read back the issues and destination documents and compare them with their sources. Check for
   edits made during conversion and include them before switching trackers. Verify rewritten
   links.
5. Save the GitHub project setting in Git metadata. Remove only source copies whose content and
   links have been verified at their destinations, including any superseded settings file.
   Remove emptied `.work` directories. Commit documentation moves and tracked file deletions
   with the outcome. Keep the conversion progress record in Git metadata. Report any remaining
   paths as unfinished conversion work.

Report the destination, issue links, checks, and any unfinished conversion work.
