# F7. Frontend "success" treated as proof

<!-- Moved verbatim from the original SKILL.md §4. Section numbers (§n) in this text refer to that layout; see the router's section map. -->

**F7. Frontend "success" treated as proof.** An order can show PAID while no money arrives. Check: orders are marked paid only inside a signature-verified webhook handler (`checkout.session.completed` or the provider's equivalent), idempotently; forging the success URL must not create a paid order.
