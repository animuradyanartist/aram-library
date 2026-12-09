# Strict production entry and migration

AGENTS.md and WORKFLOW.md are mandatory. The production entry is aram_flow.py; make.py remains a renderer for test/debug. New Post is diagnostic only (`--send none`), until a one-off workflow with the same stages and approvals is implemented.

Every real brand needs brands/<brand>/onboarding.json. Example below is deliberately incomplete, NOT valid evidence or approval. Existing brands must migrate their real saved research and approvals; no automatic grandfathering. Until then production is held, including already enrolled brands. Complete missing research; never fabricate records. JPG/PNG reference images only for model input (convert other formats first). The checker verifies existence, paths, counts and schema, not the actual contents, research authenticity, consent or aesthetic quality. The mandatory human/agent checklist remains authoritative.

```json
{
 "version":1, "brand":"<brand>",
 "research":{"report":"docs/plans/<brand>-research.md","own_posts":[],"competitors":[]},
 "draft_plan":"docs/plans/<brand>-plan.md",
 "references":{"queries":[],"items":[{"url":"https://www.pinterest.com/pin/<id>/","file":"brands/<brand>/refs/deep/01.png","principle":""}]},
 "look":{"source":"brand_research_and_references","concept":"","typeface":"","graphic_device":"","distinction":"","colour_logic":"","layout_rules":"","carousel_rules":"","avoid":""},
 "approval":{"status":"pending","by":"","at":"","verdict":"","test_image":"","phone_image":"","review_report":""}
}
```

Keep a per-run checklist of all A1–A6 and B1–B14 steps, evidence paths, actual tools and status. Existing research is reused only after reading. Never mark a skipped step complete. Where a format-specific exception applies, record the rule. Approval for the brand look, approval of a plan version, and approval to publish are three distinct decisions. The existing renderer's checks are not an artistic verdict.

The weekly builder makes one fresh role-specific model review round (five requests for photo/carousel, two for simple). This is not a claim of independent human judges. It stores the reviews and asks the final visual checker to verify fixes; incomplete reviews hold the work. Do not claim 9/10 or independent review without actual evidence. Existing test fixtures mock the evidence gate explicitly, never production.
