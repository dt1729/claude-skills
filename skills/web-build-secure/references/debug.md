# Debugging workflow

<!-- Moved verbatim from the original SKILL.md §6. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

1. **Analyse before refactoring.** One-click refactors can break working code. Ask for a read-only analysis and a plan; approve it; then change code.
2. **Read the evidence first**: server logs and the actual error. In Lovable: Try to Fix → server logs → Plan mode.
3. **Let the agent see the browser**: Chrome DevTools MCP exposes the live page, console, network and performance traces. `claude mcp add chrome-devtools npx chrome-devtools-mcp@latest`.
4. **One change at a time**, each on its own commit, so a bad fix can be reverted.
5. **Refactoring tools** such as Sourcery propose; tests decide.
6. After two failed fix attempts, stop and re-diagnose instead of prompting a third time.
