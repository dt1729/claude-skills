# Anti-patterns

<!-- Moved verbatim from the original SKILL.md §8. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

- Shipping what one prompt produced without reading the code.
- Treating a hidden URL, an unlisted route, a `robots.txt` entry, or a disabled button as access control.
- Putting any secret in a `VITE_`/`NEXT_PUBLIC_` variable "just to make it work".
- Creating Supabase tables by SQL or agent and never enabling RLS.
- Marking orders paid from the success page.
- Pasting secrets into prompts, chats, or screen recordings.
- Giving an agent production credentials or letting it run migrations against prod.
- One-click refactors with no tests and no commit to return to.
- Assuming obscurity protects a small app: new apps get probed within hours of launch.
- Relying on minification, obfuscation, or blocked DevTools to hide logic that belongs on the server.
- Enabling production source maps "to debug" and leaving them public.
- `Access-Control-Allow-Origin: *` on an API that uses cookies or tokens.
- Installing skills, prompt packs, or MCP servers without reading them.
- Saying "secure" without naming the check that was run.
