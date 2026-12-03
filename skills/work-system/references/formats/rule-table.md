# Rule table format

When work corrects a violation of an existing project rule or changes what enforces it, add or
update the affected entry during delivery. Put the table in the existing developer or architecture
document that covers the rule. If no such document exists, put the table in `docs/project.md`.
Link tables kept elsewhere from `docs/project.md` when it exists.

```markdown
| Rule | What prevents or detects a violation |
| --- | --- |
```

Link the existing rule when it is documented elsewhere. Name the enforcing code or check and
link to it in Markdown. Give the command if it can be run directly. State when a rule depends on
judgment. Keep entries current when rules or checks change. Remove retired entries and
reminders made redundant by enforcement. Preserve any reason needed to understand the rule.
