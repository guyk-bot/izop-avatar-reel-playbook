# Publishing and comment automation

[Exact historical copy](historical-draft-review.json) contains platform captions, targets, original asset and initial automation verification. The original post was later published on all seven Guy Kogen platforms. [Final cover](Selected%20Instagram%20cover.jpg) is the exact selected frame at 2.50 seconds (frame 60 at 24fps). The saved preview was verified to have the identical cover URL and video for every platform after Facebook cover support became available.

## Copyable episode-specific settings

[Guide configuration JSON](guide-settings.json) · [Final publication record](published-status.json)

- Final spoken CTA: Comment iZop, and I'll send you the link.
- Guide title: Connect Claude to iZop
- Public guide: https://www.izop.ai/ai-mode/claude
- Keyword: IZOP
- Offer kind: content_guide
- matchAnyComment: true
- hideKeywordComments: false
- Main caption line for Instagram: Comment iZop and I’ll DM you the link.
- Main caption line for Facebook: Comment iZop and I’ll send you the link in Messenger.

For a new creator, use their connected authorized Instagram professional account and Facebook Page and their own brand. The playbook's [shared AutoDM setup](../../../publishing/AUTODM_SETUP_AND_QA.md) and [instant delivery operations](../../../publishing/INSTANT_AUTODM_OPERATIONS.md) govern account setup, webhook responses, permissions and recovery. The episode's specific CTA and guide take precedence over the VIDEO keyword in older examples. The owner-only native campaign may require the creator's profile/Page to be connected under the eligible owner workspace. A separate independent account may have a different feature entitlement, verify through the actual app.

1. Select the exact finished MP4 or Library asset and the correct new creator's accounts. Create one draft with Instagram, TikTok, YouTube, Facebook, X, LinkedIn and Threads unless explicitly narrower. No Pinterest. Adapt each exact sample caption, using the CTA first for Meta, five relevant hashtags per caption/description and correct public URL. Do not add an expired coupon or claim that the new actor used Guy's references.
2. Configure the shared native guide automation on the real draft before publication. Verify the exact ID, both Meta platforms and guide parameters. Do not silently fall back to keyword-only matching. The user requested that eligible comments trigger regardless of typos/words. Use actual plugin/application's current authorized interface and check verified: true.
3. Review all seven captions and playable exact media. Pick the selected frame on each supported platform. Current live Facebook cover selection was added during this production. Recheck capability rather than assuming it is unavailable. Verify that all saved cover images match. Choose correct current TikTok/YouTube settings including AI-generated disclosure, public visibility if approved and relevant audience designation. Click final native approval to publish only after review.
4. Verify status on the same post. All seven historical targets reported POSTED. Do not retry a successful or processing destination. If partial failure, inspect actual error and use a scoped retry of that same post with required consent.
5. Real test on **each** Meta platform from a separate authorized eligible account. Comment the CTA, check public reply and correct DM sender. Tap Get guide/send access, follow confirmation, and verify immediately received link, then open it in the in-app browser. Test a fresh account/comment with unrelated text or typo as well. Record exact comment-to-DM, button-to-response and total link delivery times. Previous workflows had ~60 s button delay and 404s. Aim at near-instant, record actual latency and diagnose backend/webhook per the shared runbook. Do not claim live success from a saved config.
6. Complete the [AutoDM test record](../../../publishing/autodm-test-record.md) for this creator. For this case the saved automation verified matchAnyComment and guide URL; the seven live social statuses verified publication, but this specific post's end-to-end DM test results were not supplied and must be performed independently.

Use the existing [social caption guidelines](../../../publishing/CAPTION_GUIDELINES.md) for platform formatting. The older shared instructions use VIDEO as an example; this episode uses IZOP.
