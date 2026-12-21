# AutoDM setup and end-to-end checks for Instagram and Facebook

Use this runbook for each Reel that promises a guide in exchange for a comment. The Solo Creator Reel uses `VIDEO` and the same public AI avatar article. The procedure also works for a different approved keyword and public HTTPS guide URL. Complete the publishing review before any public action. Read the [instant AutoDM operations guide](INSTANT_AUTODM_OPERATIONS.md) for the deployed implementation, multi-account onboarding, webhook requirements, and troubleshooting for slow replies.

## 1. Connect from a new computer or chat

1. Pull the latest version of the repository and open its folder in ChatGPT, Codex or the collaborator's AI chat. In ChatGPT, install/select the [official iZop connector](https://chatgpt.com/plugins/plugin_asdk_app_6ac85cb3ec00819192f40ad78808c024), connect the authorized iZop account and select iZop in the conversation. Each collaborator uses their own authorized login.
2. Ask the chat to call `list_connected_accounts`. A successful response must identify the intended iZop brand, Instagram professional account and Facebook Page. Record the exact social handles/Page name and the brand ID in the working handoff. Each social account must be connected and authorized to publish. If one is missing, use `open_social_connection` or the [iZop connected accounts settings](https://www.izop.ai/dashboard/account#connected-accounts) so the creator can authorize it through iZop.
3. The existing guide AutoDM implementation is currently restricted to Guy's eligible iZop owner account. The creator's own accounts can publish and send messages through the creator's designated brand within that owner workspace, when connected with the creator's authorization. A collaborator can prepare the draft with their assigned access. The authorized owner must save the guide automation. A separate iZop workspace or a team account cannot inherit the owner capability from this repository. Do not use another creator's socials or share owner credentials. If the capability is unavailable, hand the exact draft ID and approved values to Guy before publishing.
4. Check that `set_comment_guide_automation`, `list_draft_posts`, `preview_draft_post` and the publishing tools are callable. For a sign-in error use [iZop plugin settings](https://chatgpt.com/settings/plugins-settings/plugin_asdk_app_6ac85cb3ec00819192f40ad78808c024) and choose Connect/Reconnect, then repeat `list_connected_accounts`. A missing tool may be a chat-host limitation. Try regular Chat at [chatgpt.com](https://chatgpt.com/) with @iZop, or contact the owner for the authorized setup. Use actual server permissions and responses to establish eligibility.

## 2. Verify the exact guide and keyword

The approved Solo Creator campaign values are:

| Field | Value |
| --- | --- |
| Keyword | `VIDEO` |
| Guide title | How to Make an AI Avatar Reel in iZop and Schedule It From ChatGPT |
| Guide URL | https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide |
| Instagram caption first line | Comment VIDEO and I’ll DM you the full guide. |
| Facebook caption first line | Comment VIDEO and I’ll send you the full guide in Messenger. |

The URL above returned HTTP 200 with the expected article title in an unauthenticated check on 2026-12-21. Recheck at the time of every new post. For a new resource, submit the exact approved public HTTPS URL, including any necessary query parameters. If iZop normalizes the URL, confirm the returned destination still opens the intended guide. The current connector accepts public HTTPS destinations, including iZop blog articles and Resources pages. Open the link in a signed-out/private browser, verify the actual expected title and content, and check it loads on a phone. A redirect is acceptable if it lands on the intended public guide. Resolve 404s, private permissions, login redirects and wrong content before proceeding. The connector stores the link and does not fetch it to test the destination.

Use the exact agreed keyword in the spoken CTA and both Meta captions. Keep it a distinctive word. The connector supports 2–32 letters, digits or underscores, and uppercases it on save. Set `matchAnyComment: true` for guide campaigns. The CTA keyword remains useful in the Reel and caption, and any eligible top-level comment triggers the same guide flow, including typos, unrelated words and emoji. Use keyword-only matching only when explicitly requested. Keep the same title and link unless the creator approves a different guide. Review the [caption guidelines](CAPTION_GUIDELINES.md) for all requested platforms.

## 3. Save exactly one draft with its automation before publication

1. Find the finished video in Library or upload the actual final MP4. Search existing drafts for the intended Reel. Reuse the correct saved draft or create one Composer draft for all requested destinations, with the actual playable media and platform-specific captions. Verify both Meta accounts are the intended creator's accounts, both captions include the agreed keyword, and the draft has status `DRAFT`. Save its real post ID.
2. With the creator's explicit instruction to set up this flow, the authorized owner calls the native connector tool `set_comment_guide_automation` using these arguments. Replace the placeholders with the real draft and brand IDs returned by iZop. For another guide substitute its approved keyword, title and URL.

```json
{
  "brandId": "<resolved brand ID>",
  "postId": "<exact existing Composer draft ID>",
  "keyword": "VIDEO",
  "matchAnyComment": true,
  "title": "How to Make an AI Avatar Reel in iZop and Schedule It From ChatGPT",
  "guideUrl": "https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide",
  "confirm": true
}
```

3. Inspect the returned saved configuration. The response must show `verified: true`, the same `postId`, `status: DRAFT`, both intended platforms, and this rule. If only one Meta destination was intentionally requested, verify that one. The response is evidence that the automation has been persisted.

```json
{
  "offerKind": "content_guide",
  "keywords": ["VIDEO"],
  "matchAnyComment": true,
  "guideUrl": "https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide",
  "title": "How to Make an AI Avatar Reel in iZop and Schedule It From ChatGPT",
  "hideKeywordComments": false
}
```

If the tool reports the draft changed, reload the same draft, check the media, captions, targets, and retry the authorized configuration only if necessary. When the tool is missing or the account is ineligible, send the draft ID and values to the eligible owner for setup. If the post is already published, this tool rejects it. Ask the authorized owner or iZop support to inspect and repair the existing post's saved rule without republishing it. A manifest, caption, saved preview or repository commit by itself cannot activate AutoDM.

4. Open one combined saved publishing review (`preview_draft_post` with `publish-preview:<postId>` or the current connector's equivalent). Show the actual video, captions, accounts, cover options and any other required platform settings. Resolve the user's choices and obtain approval of that exact review before publishing or scheduling. If publishing through the review card, execute its approval command once. Check the returned status before retrying anything. A save of the AutoDM rule is separate from approval to publish.

Publish using iZop so the media can be linked to the saved post. Uploads made manually in Instagram/Facebook, through the email-links workflow or by other schedulers need an actual linked platform post target on the same iZop record. Do not assume an analytics import establishes that linkage. Verify the existing post linkage or hand it to the owner for repair before promising automated messages.

## 4. Verify the live post and both delivery paths

Use `preview_draft_post` with `postId: "post-status:<postId>"` to inspect the same saved post after approved publication. Confirm the Instagram and Facebook entries are `POSTED`, their handles/Page names match, each has a working public permalink, and iZop is linked to that actual platform post. If status is pending or failed, keep the automation unverified. Never create a duplicate post as a retry. Record each live permalink for QA.

Test using an eligible real secondary account with permission to participate in the test. Test on the published post, using a new top-level public comment, such as `VIDEO` or an unrelated comment. Use a personal tester account rather than a Page or the account which published the Reel. Avoid repeatedly commenting as the same tester. Both the public reply and the private guide are sent by the publishing creator's connected account. The server chooses an appropriate acknowledgement from its existing variations, so the exact wording may differ.

### Instagram

- From the tester account, leave `VIDEO` under the live Reel. Check that the correct Instagram creator replies publicly under that comment. The reply should direct you to the DM/access button.
- Open the tester's Instagram DMs, including Message Requests, and confirm the DM came from that same creator. Tap **Get guide**. Previously delivered messages may still say **Send me the access**, which remains supported.
- For a tester who already follows the creator, expect the final guide. When Meta explicitly says a tester does not follow, expect **Follow profile** and **I'm following**. Follow the correct profile and tap **I'm following**. If Meta cannot provide follow status, the existing flow releases the guide rather than keeping the viewer in a loop.
- For the Solo Creator blog link, the final DM normally has **Open guide**. Some Resources or Drive guides show **Free Guide** plus **iZop AI**. A plain text URL is the supported fallback if Meta rejects buttons. Tap the actual guide control, confirm the exact expected destination and check that the whole public article loads in Instagram's in-app browser. Verify both existing-follower and newly-following paths with separate authorized testers when possible.

### Facebook

- From an eligible personal tester account, leave `VIDEO` on the creator's live Facebook Reel/post. Confirm a public comment reply from the correct Facebook Page and a private reply from the same Page in Messenger (check requests).
- On a new Facebook request, the first private message shows **Follow page** and **I'm following** together, saving a tap. Follow the correct Page and tap **I'm following**. Previously delivered access-button messages still work. Facebook does not supply the Instagram-style follow verification, so the existing implementation accepts that tap as confirmation. If Meta rejects the initial button message, the supported implementation can deliver the plain guide URL directly.
- Open the final **Open guide** button or the actual plain/Free Guide URL. Confirm the correct article loads in Messenger's browser. Both public acknowledgement and actual private guide delivery must be verified.

### Additional checks

- Use a fresh authorized tester to leave a typo such as `vide`, an unrelated comment or an emoji. Verify the same public reply and guide DM. The publishing account's own comments and nested replies are excluded. The delivery is deduplicated per viewer and post; use different testers to verify different wording, and check that repeat comments do not resend the guide.
- A viewer is eligible for one guide delivery per platform post. A repeated keyword by the same viewer on that same post is not a fresh delivery test. Use another eligible tester for a clean retest. The same viewer may request a different guide on a different post.
- The intended experience is an immediate response to every access/follow button tap. iZop's live Meta webhook handles both supported postback formats and a uniquely matched button-title message, ahead of ordinary Inbox refresh or background scanning. The fallback worker retries delivery if a live request fails. Time the tap-to-response steps on both platforms. A reply that consistently takes tens of seconds or minutes suggests the fallback path or a provider delay and needs investigation, even if the guide eventually arrives. The operator can look for `[webhooks/meta] offer tap` in production runtime logs and compare `eventAgeMs`, `elapsedMs`, and `result` (`follow` or `sent`). Do not mark the latency check passed on fallback-only delivery. No automated comment or DM should be manually sent by the AI chat as a substitute for this live test.

## 5. If the test fails

| Symptom | Diagnose and recover |
| --- | --- |
| Wrong public reply or DM sender | Compare the published post's actual Instagram handle/Page, original saved draft targets and connected brand. Escalate a wrong published destination to the owner. |
| No public reply or private message | Confirm an eligible top-level comment, distinct tester, actual linked `POSTED` target, verified saved `content_guide` rule with `matchAnyComment: true`, and eligible owner. Check Message Requests, connection state, and whether the tester has already received the guide on this post. Have the owner inspect Meta permissions, webhooks and the delivery worker if the issue persists. |
| Public reply arrived but no DM | Check message requests, tester messaging eligibility and any prior delivery. Check the actual Meta messaging permission and delivery result. The acknowledgement alone is insufficient. |
| Access button does nothing | Verify correct sender and DM conversation, tap the original access button once, wait for the follow or guide response. Check webhook/postback permissions and background tap processing with the owner if it remains stuck. |
| The guide arrives only after 30–60 seconds | Check the live webhook logs in iZop. A Facebook Login Instagram account requires the separate **Unified Login** Instagram callback and subscriptions for `comments`, `messages` and `messaging_postbacks` in Meta's App Dashboard. The legacy Instagram Login callback alone does not cover that connection. The connected Page must also be subscribed to the app. Ask the owner to verify both app-level and account-level webhook configuration before changing the Reel. |
| Instagram keeps asking to follow | Confirm the tester followed the exact creator account; tap **I'm following** once. If it continues, ask the owner to review the follow-status response and delivery stage. |
| Facebook Page is not receiving comments or messages | Check the Page is still connected with required Page publishing, comment and messaging permissions. The server's Page feed webhook subscription and Messenger postback handling must be active. Reconnect only through the authorized iZop UI if needed. Check actual delivery again on the same post. |
| The guide link returns 404, login or the wrong guide | Capture the actual URL from the DM. Compare it with the saved rule and public article; check a signed-out browser and the Instagram/Messenger in-app browser. Have the authorized owner correct the actual deployed guide or the stored URL on the original post. Previously delivered messages remain unchanged; use a fresh eligible tester after repair. |
| Tool reports owner-only, draft unavailable or another brand | Report the actual error and hand the existing draft ID/targets/values to the authorized owner. No chat prompt, credentials copied from another PC or repository edit changes server access. |
| A native or email-links upload is visible but automation never starts | Verify the uploaded media is linked to the planned iZop target with a real platform post ID. Ask the owner to inspect the linking status. Do not publish a second copy. |

For an operator with access to the iZop app repository, current implementation references are [connector configuration](https://github.com/guyk-bot/iZop/blob/main/apps/web/src/lib/agent/agent-comment-guide.ts), [delivery and follow checks](https://github.com/guyk-bot/iZop/blob/main/apps/web/src/lib/social/process-social-comment-offers.ts), [message buttons](https://github.com/guyk-bot/iZop/blob/main/apps/web/src/lib/social/comment-offer-copy.ts), [instant webhook](https://github.com/guyk-bot/iZop/blob/main/apps/web/src/lib/social/instant-comment-delivery.ts), and [fallback tap polling](https://github.com/guyk-bot/iZop/blob/main/apps/web/src/lib/social/poll-offer-taps.ts). Check current behavior when diagnosing account-specific errors. The app repository is optional for the creator's normal publishing workflow.

## 6. Record a pass or pending result

Copy [the delivery QA template](autodm-test-record.md) into the episode's working folder. Complete the account, draft, exact URL/title/keyword, save response, publication and independent Instagram/Facebook checks. Record the date and evidence of the actual public reply, private message, follow step and final opened URL. Store sensitive screenshots privately with tester names/messages redacted before sharing. Keep credentials, tokens, cookies and private conversations out of GitHub.

Use `configured_draft` after the saved automation has been verified, `published_pending_test` after publication, `active_tested` only after all requested platforms actually pass the guide test, and `failed_needs_repair` with the specific failure when a test fails. If one platform passes and the other is unverified, retain each platform's result separately and report the overall campaign as pending. The result must be confirmed separately for each creator's new Reel.

## Copy-ready instruction for a new chat

```text
Read this AutoDM runbook and the campaign's saved guide values. Use @iZop in the intended workspace. Resolve my own Instagram professional account and Facebook Page with list_connected_accounts; use the same existing Reel draft and exact video if one exists. Confirm these are the publishing creator's accounts. Put the agreed CTA keyword first in both Meta captions and enable `matchAnyComment: true`. Verify that the actual guide URL opens publicly with the expected title. Have the eligible owner call set_comment_guide_automation on that exact DRAFT and verify the saved rule has `matchAnyComment: true` and both platforms. Show one combined publishing preview with the real video, captions and covers; wait for my publishing approval. After approved publication, inspect post-status for both destinations and record the live permalinks. Read the instant AutoDM operations guide. Repeat the account setup for each intended creator brand. Guide me or an authorized secondary tester through the actual public-comment, private-access, follow, and opened-guide checks on Instagram and Facebook separately. Record first-DM and each button-response timing. Test a typo or unrelated comment with a fresh tester and verify the same publishing sender. Record every result in the delivery QA template. Keep the test status pending until the real guide opens from the actual private message on both platforms. If anything fails, diagnose the same post and hand off any account-access problem to the owner. Never publish a duplicate or claim delivery from only a saved draft or public acknowledgement.
```
