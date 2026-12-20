# Build workflow

<!-- Moved verbatim from the original SKILL.md §2. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

1. **Pick the lane.** One-prompt builders (Readdy, Emergent, MGX, Lovable, Accio) suit brochure sites and prototypes. Anything with accounts, payments, or user data goes through a code workflow you can review. A 60-second build is a draft, not a launch.
2. **Scaffold** Next.js + Tailwind with Claude Code. Add Framer Motion (now published as `motion`) only for motion that DESIGN.md specifies.
3. **Write DESIGN.md first** (§3) so the model stops guessing.
4. **Build section by section**, not one giant prompt. Review each diff before the next section.
5. **Screenshot-to-build**: give a reference screenshot and rebuild it. Expect roughly 70–80% accuracy; plan for the rest: responsive states, accessibility, empty and error states. Only clone designs the user has rights to.
6. **Components**: v0 or 21st.dev prompts. Read a third-party prompt and its generated code before accepting it.
7. **Third-party skills and prompt packs** (e.g. "UI UX Pro Max", template libraries): community resources that may copy scripts into the project. Read them and ask the user before installing. They are optional, not a secret ingredient.
8. **Autonomous agents** (Jules, OpenClaw, local Ollama + Claude Code): give a goal, but scope the credentials. No production database URL and no broad cloud token in an agent session; keep dev, staging and prod separate (see F9).
9. **Know the bill.** A solo app with ~20K users can run on a few hundred dollars a month across hosting, UI generation, database and domain. Set spend caps on every metered API before launch.

**Hype filter.** "A $10K website from four steps" is a workflow pattern wrapped in marketing. Use the pattern; ignore "agencies are dead". Keep the technique from sponsored demos and drop the pitch.
