# Set up public replies and guide DMs for another creator

The goal is for the **creator’s own Instagram profile and Facebook Page** to reply to any eligible top-level comment on their Reel and send the guide privately. The iZop brand determines which profiles publish and respond. The public link is [the AI avatar Reel guide](https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide).

Read the [AutoDM setup and end-to-end QA runbook](AUTODM_SETUP_AND_QA.md) for the exact connector call, permission requirements, Instagram/Facebook follow steps, link checks and recovery. Copy the [delivery test record](autodm-test-record.md) for every new episode. Follow [instant AutoDM operations](INSTANT_AUTODM_OPERATIONS.md) for connecting multiple creators, webhook verification and response-time diagnosis.

## Choose the workspace and sender accounts

- **Creator's accounts in Guy's iZop workspace.** With the creator’s authorization, connect their Instagram professional account and Facebook Page to a separate brand in Guy’s iZop workspace. Use the official [iZop account connection flow](https://www.izop.ai/help). Guy configures the automation as the eligible workspace owner. The connected creator’s account or Page sends the replies and DMs from that post. Confirm the exact Instagram handle and Facebook Page before saving. The expected social sender is the account publishing the Reel.
- **Creator's standalone iZop workspace.** An independent iZop workspace can prepare posts, but the existing native comment-guide automation used for Guy’s Reel is restricted to Guy’s owner workspace. A prompt or repo checkout cannot enable it for a separate iZop account. If iZop reports that guide delivery is unavailable, keep the draft pending and report the account restriction.

On the other computer, clone or pull this private repo and open the folder in the chat. Connect the correct workspace via the [official iZop plugin](https://chatgpt.com/plugins/plugin_asdk_app_6ac85cb3ec00819192f40ad78808c024). Use individual logins and the in-app account connection. If a chat can’t read the repo, attach [the starter prompt](starter-prompt.md) and [the campaign settings](avatar-guide.json).

## For each new Reel

1. Provide the finished MP4 or its exact Library asset name, the creator’s brand, their connected accounts, Instagram handle and Facebook Page. Use one Composer draft with the requested profiles and platform-specific copy from the [caption guidelines](CAPTION_GUIDELINES.md). Put **Comment VIDEO** first in both Meta captions, with no direct guide URL. Use the guide navigation path for TikTok, YouTube and Threads, and the direct guide URL for X. Use exactly five relevant hashtags in each caption or description.
2. On that unpublished draft, have the eligible owner call `set_comment_guide_automation` with the exact post ID, CTA keyword **VIDEO**, `matchAnyComment: true`, the [same public guide](https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide), and title. Confirm `verified: true`, the saved configuration, displayed accounts, and guide URL. The [runbook](AUTODM_SETUP_AND_QA.md#3-save-exactly-one-draft-with-its-automation-before-publication) contains the copyable arguments and expected returned rule.
3. Verify the exact Reel, saved platform-specific captions and available thumbnails in one combined iZop preview of all requested platforms. Check that the guide opens when signed out. Publish only after the review is approved.
4. After publishing, check `post-status:<postId>` for both live targets. Leave a top-level comment from a separate eligible account on each platform, and use a fresh tester to verify a typo or unrelated comment. Verify both actions came from the creator’s published account: a **public reply** under the comment, such as “Check your DMs, tap the button inside,” and a **private message** with the guide-access button. Tap it, complete the follow step where applicable, and open the actual guide in the social in-app browser. Instagram checks the follow when Meta provides a result. Facebook normally asks the viewer to confirm that they followed and may fall back to a direct link when Meta rejects the initial button. Record separate results in the [delivery test record](autodm-test-record.md), including the comment-to-DM response and every button tap. Repeat for every creator account.

The existing guide flow supplies variations of the public reply. It applies to qualifying comments on the configured post. When verifying the setup, check both the public reply and the DM. A saved caption or a public comment reply by itself does not confirm DM delivery.

| If something is missing | What to check |
| --- | --- |
| Wrong social sender | Verify the Instagram handle and Facebook Page on the saved draft. Resolve from the creator’s intended brand. |
| Only the Reel is visible | Check for the saved **VIDEO** guide automation and whether the post is already live. |
| Guide delivery is unavailable | Check whether the draft belongs to Guy’s eligible owner workspace. Keep a separate workspace’s draft pending until its automation is set up through an authorized option. |
| A DM opens a 404 | Check the exact public article URL before approving a post. |
| An unrelated comment gets no reply | Verify that the stored rule has `matchAnyComment: true`, the commenter is eligible, and the guide was not already sent to that viewer for this post. |

[Caption guidelines](CAPTION_GUIDELINES.md) · [Campaign settings](avatar-guide.json) · [Copy-ready starter prompt](starter-prompt.md) · [AutoDM setup and QA](AUTODM_SETUP_AND_QA.md)
