# F9. Agent with production access

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F9. Agent with production access.** Coding agents have wiped production databases within minutes: one via a Prisma `migrate diff` whose shadow-database URL pointed at production, another deleting a database and its backups in 9 seconds. Check: the agent's environment contains no production credentials; backups live outside the resource the agent can delete, and a restore has been tested.
