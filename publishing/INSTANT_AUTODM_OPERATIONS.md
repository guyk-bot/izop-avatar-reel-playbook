# Instant Instagram and Facebook guide automation

The instant comment-to-DM system runs on the deployed iZop backend. A collaborator can use it from another computer through the official iZop MCP connector and the appropriate connected brand. Each creator's Instagram professional account and Facebook Page send their own replies and DMs. Every eligible top-level comment qualifies, including a typo, an unrelated word, or an emoji.

Use the [AutoDM setup and QA runbook](AUTODM_SETUP_AND_QA.md) for the exact publishing workflow and the [delivery test record](autodm-test-record.md) for every new Reel.

## 1. Onboard each creator and their accounts

1. Pull this repository to the new computer, open it in the chat, and connect [iZop](https://chatgpt.com/plugins/plugin_asdk_app_6ac85cb3ec00819192f40ad78808c024). Use the creator's authorized team access and select the intended iZop workspace.
2. Call `list_connected_accounts`. Record the actual brand, Instagram handle, and Facebook Page for each creator. Confirm all intended destinations are connected and available for publishing. Use `open_social_connection` or [iZop account settings](https://www.izop.ai/dashboard/account#connected-accounts) for the creator to authorize missing or expired connections.
3. The native personal guide automation currently requires the eligible iZop owner (Guy) to save the rule on a post owned by that workspace. The owner can configure guides for multiple creators' authorized social accounts under separate brands. Team members use their own logins to prepare drafts. Ask the owner to configure the exact saved draft when the connector returns an owner-only or unavailable error. An independent iZop workspace requires server-side eligibility before this private feature can be activated.
4. For each brand, use only its own authorized Instagram and Facebook destinations. Repeat the setup and live delivery check for every creator and account pair. If different creators need different guide URLs, prepare separate saved posts with their own rules.
5. All messaging is handled by the deployed server. The creator's computer needs the connector and this repository. The Meta application and its webhook configuration are managed centrally by the iZop operator.

## 2. Configure every new Reel

Create or reuse one saved iZop Composer draft for the intended creator. Attach the final video and keep the guide CTA first in the Instagram and Facebook captions. Keep the original draft ID throughout review, publication, and troubleshooting.

The eligible owner calls `set_comment_guide_automation` with actual values from the draft and connected accounts:

```json
{
  "brandId": "<actual brand ID>",
  "postId": "<actual saved DRAFT ID>",
  "keyword": "VIDEO",
  "matchAnyComment": true,
  "title": "<approved guide title>",
  "guideUrl": "<verified public HTTPS guide>",
  "confirm": true
}
```

Use the approved CTA keyword and resource for this Reel. For the shared Solo Creator guide, use the [AI avatar Reel guide](https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide). For a new Muse transformation Reel, use the [Muse Video 2 guide](https://www.izop.ai/blog/muse-video-2-avatar-transformation-guide) when the Reel promises that resource.

Confirm that the tool returns `verified: true`, the original `postId`, correct Meta destinations, and the exact saved rule containing `offerKind: "content_guide"`, `matchAnyComment: true`, the approved URL and title, and `hideKeywordComments: false`. If a chat host omits the new option, new guide rules default to all comments on the current backend. An existing keyword-only rule retains its explicit setting until the owner saves `matchAnyComment: true`. Inspect the returned rule in all cases.

After the publishing preview is approved, publish the same draft and verify the real live targets. An existing published post needs the owner to review and repair its saved automation in place when necessary.

## 3. Viewer experience

Every eligible commenter gets the guide workflow once for that specific platform post. A public acknowledgement directs them to their private access message. The same viewer can obtain a guide from another post.

- **Instagram.** The initial DM says “Your guide is ready ⚡” with **Get guide**. If Meta confirms the viewer follows the creator, send the guide immediately. If Meta explicitly says they do not follow, show **Follow profile** and **I'm following**. Send the guide when they follow and confirm. If the follow status cannot be determined, the existing flow releases the guide.
- **Facebook.** The first private message normally shows **Follow page** and **I'm following** together to save a step. The confirmation tap releases the guide. The existing provider-rejection fallback can send a plain link.
- **Final message.** The approved guide URL is used for **Open guide** or the supported **Free Guide** control. A plain URL is the fallback for an actual Meta button rejection. Verify the opened destination on mobile.

Previously sent messages with **Send me the access** are still supported. The publishing account's own comments, nested replies, and comments with no identifiable author are excluded from all-comments delivery. Repeated comments by a viewer who already received the workflow for that post are deduplicated.

## 4. How instant delivery works

These are server-side behaviors already deployed for the authorized workspace.

| Step | Implementation |
| --- | --- |
| New comment | Meta sends a signed webhook. iZop resolves the exact publishing account and media, then processes the comment immediately through the existing delivery worker. |
| Button interaction | The webhook consumes postback payloads and recognized button titles with a uniquely matched pending delivery. It acknowledges Meta and prioritizes the reply before Inbox cache refresh. |
| Account isolation | The handler checks the source account, including the legitimate linked Page where applicable, and the original recipient before claiming the delivery. A mirrored event from a different connected account is ignored. |
| Responsive sending | Guide sends and Instagram follow checks receive interactive priority and a bounded Meta API reserve. The follow lookup has a 2.5-second request timeout. |
| Retry and duplicate protection | A cross-instance claim prevents two workers from answering one tap. Failed sends release the claim and are queued for retry. The existing every-minute fallback worker handles missed events, with a second tap check when needed. |
| All-comments rule | Each saved content-guide campaign independently resolves its keyword and public guide. `matchAnyComment: true` accepts eligible top-level comments regardless of the text. |

The last live Instagram follow interaction reported by Guy after the account-binding fix was confirmed instant. The production event recorded 1,036 ms of webhook age and 1,620 ms handler time. This is one observed interaction, with Meta delivery time dependent on the actual account and event. A fresh non-keyword account test was still pending on that Reel at the time of this record. The saved rule is enabled and the regression tests cover typos and unrelated comments.

## 5. Central webhook setup for new or reconnected accounts

The iZop application operator handles this in the authorized Meta Developer Console and production hosting settings. Creators connect their accounts through iZop.

| Connection | App-level subscription | Account-level subscription |
| --- | --- | --- |
| Instagram connected by Facebook Login | Instagram API **API setup with Unified login** → Configure webhooks. Subscribe to `comments`, `messages`, `messaging_postbacks`. | Check the linked Facebook Page's subscribed app and messaging fields. |
| Instagram connected directly by Instagram Login | The separate Instagram Login webhook configuration for `comments`, `messages`, `messaging_postbacks`. | The actual Instagram professional account must be subscribed. |
| Facebook Page | Page webhook with `feed`, `messages`, `messaging_postbacks` and applicable inbox fields. | The Page must be subscribed to the same app, with `feed` for campaign comments and messaging fields for replies. |

The configured callback is `https://izop.ai/api/webhooks/meta`. The app operator provisions the verification credentials through production secrets and confirms signature verification. Keep secrets, account access tokens and test conversation data out of this repository.

The campaign subscription worker checks connected Instagram and Facebook accounts with eligible scheduled or posted campaigns. It refreshes successful subscriptions hourly and retries failed subscriptions after five minutes. Facebook Login Instagram uses the linked Page for messaging subscriptions even if the Facebook Page is not a campaign destination. On an older or reconnected account, check both app-level and account-level subscriptions and resolve permissions through the authorized account connection.

The authoritative details are in [iZop's Meta webhook setup](https://github.com/guyk-bot/iZop/blob/main/docs/META_INBOX_WEBHOOKS.md) and [the campaign subscription worker](https://github.com/guyk-bot/iZop/blob/main/apps/web/src/lib/social/ensure-comment-webhooks.ts).

## 6. Verify each account and every new post

1. Use `preview_draft_post` with `postId: "post-status:<postId>"` to confirm the actual Instagram and Facebook targets are posted and linked to the saved automation. Record the public permalink and exact publishing sender.
2. With separate authorized real testers, leave a new top-level comment from someone who has never received the workflow on that post. Test a regular keyword and a typo or unrelated comment with different testers. Check the public acknowledgement, first DM, and sender. Measure comment-to-first-DM latency.
3. On Instagram test an existing follower and, where practical, a new follower. On Facebook complete the Page follow confirmation. Time each actual tap until the next message appears. Open the final URL and check the intended article.
4. When several creator accounts are linked, test each account individually. Verify a tap in one conversation receives its reply from that same publishing account. If practical, have an authorized tester request different guides on two separate accounts and confirm each actual URL.
5. Test a repeat comment by an already served viewer to confirm one guide workflow per viewer per post. Publishing-account comments and nested replies should not trigger.
6. Record the actual timings and opened article in the [delivery test record](autodm-test-record.md). The desired live experience is a response within a few seconds under normal provider conditions. Investigate sustained tens-of-seconds waits or fallback-only delivery. A real test is required to mark an account's flow verified.

## 7. Diagnose a delayed or missing DM

| Observation | Operator check |
| --- | --- |
| No automation after comment | Verify exact live post linkage, eligible owner, connected account, `matchAnyComment: true`, top-level comment, identifiable author and whether a previous guide was sent to the same viewer. |
| Public reply or DM arrives after 30–60 seconds | Inspect `[webhooks/meta] webhook received` and the comment callback. Confirm the correct app-level and account-level subscriptions and actual connected account. The delayed result may have been delivered by the backup worker. |
| First DM arrives quickly, access or follow tap takes 30–60 seconds | Check a real button tap in production logs for `[webhooks/meta] offer tap`. Confirm the event arrived with the expected postback or uniquely matched button title. Compare `eventAgeMs` (provider-to-handler delay), `elapsedMs` (handler time), and result `follow` or `sent`. Inspect `[social-starter] ignored mirrored offer tap` for a mismatched source account or recipient. |
| No postback reaches the server | Check the correct Meta login mode and subscriptions, especially the **Unified Login** Instagram callback for Facebook Login connections. Verify the linked Page is also subscribed. |
| Event reaches server but send fails | Check `[webhooks/meta] offer tap failed`, the deferred retry result, Meta rate limits, account permissions, and messaging eligibility. Keep the same post and original campaign. |
| Actual guide is wrong or 404 | Open the URL signed out. Compare the saved guide rule and final DM. Have the owner fix the original campaign or deployed article. Test with a fresh viewer. |
| The chat cannot configure the automation | Confirm the selected brand, owner eligibility and actual tool response. Pass the post ID, exact guide, and intended accounts to the eligible owner. |

A correctly ignored mirrored event can appear in logs while the valid publishing-account event succeeds. Preserve the account/recipient identity checks and retry/deduplication logic when maintaining the server. Keep automatic messaging within the existing iZop workflow.

## 8. Source and verification history

The backend changes below are already committed to iZop's main branch. These links are intended for the authorized application operator and anyone maintaining the implementation.

| Change | Source |
| --- | --- |
| Real-time comment and button event callbacks | [83ea66c51](https://github.com/guyk-bot/iZop/commit/83ea66c51) |
| Short access/follow flow and Unified Login setup | [ca32ee4c9](https://github.com/guyk-bot/iZop/commit/ca32ee4c9896cf0c82218f2881dd14fed2e34a6d) |
| Correct publishing account and recipient binding, interactive Meta reserve | [1d8422e24](https://github.com/guyk-bot/iZop/commit/1d8422e247793af945b50edcd2a66c32ffbd4705) |
| All-comments default for new guide campaigns | [5935a5a4a](https://github.com/guyk-bot/iZop/commit/5935a5a4accb91efbc21c0aab3041741caea3cf2) |

The all-comments deployment was verified Ready on `www.izop.ai` at deployment `dpl_7X5cNaFsbmgV7V8TMyMfY1UC6Mbp`. The related verification run passed 44 tests in six suites.

To rerun the relevant tests, from the authorized iZop source checkout's `apps/web` directory run:

```powershell
npm test -- --runInBand --runTestsByPath src/lib/agent/__tests__/agent-comment-guide.test.ts src/lib/social/__tests__/process-social-comment-offers.test.ts src/lib/social/__tests__/instant-offer-taps.test.ts src/lib/social/__tests__/ensure-comment-webhooks.test.ts src/lib/__tests__/meta-webhook-retry.test.ts src/lib/__tests__/meta-graph-interactive-reserve.test.ts
```

## Copy-ready prompt for the other computer

```text
Read AGENTS.md, the AutoDM setup and QA runbook, and the instant AutoDM operations guide in this repository. Use the official iZop connector and the authorized workspace to resolve the creator's own connected Instagram profile and Facebook Page. Repeat the setup for every intended creator brand and account pair. Reuse the actual saved Reel draft, CTA and public guide for each campaign. Have the eligible owner save set_comment_guide_automation with matchAnyComment: true and verify the persisted rule, intended accounts, and exact guide URL. Present the actual video, captions and covers for publishing approval. After publication, check the original post's real platform targets, then use authorized fresh testers to check a typo or unrelated top-level comment, public reply, first private message, every follow/access tap, correct sender, and final opened guide. Record response timings and verify each account independently. If a reply takes tens of seconds, follow the instant delivery diagnostic instructions and escalate any central webhook or access problem to the authorized iZop operator. Keep the same post and avoid duplicate replies. Use each creator's authorized accounts and the guide that their own Reel promises.
```
