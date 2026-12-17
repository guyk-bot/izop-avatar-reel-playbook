# Publish an avatar Reel from another computer

The iZop workspace stores the connected accounts, Composer drafts, and the guide automation. Set up the connection once on the other computer, then save the guide automation on **each new draft**. This private repository provides the instructions and campaign settings. The guide readers receive is the [public iZop article](https://www.izop.ai/blog/ai-avatar-reel-chatgpt-guide).

## One-time setup

1. Sign in to GitHub with access to this private repo. In GitHub Desktop, choose **File → Clone repository**, select `guyk-bot/izop-avatar-reel-playbook`, and open the cloned folder in Codex or your coding chat. From an existing checkout, pull the latest `main` before starting. In a chat that cannot read the repo, attach [the starter prompt](starter-prompt.md) and [the campaign settings](avatar-guide.json).
2. Sign in to the same iZop workspace. For Guy’s posts, choose the **Guy kogen** brand. Confirm it lists **@guy__kogen** on Instagram and **Guy kogen** on Facebook. Check the full list of destinations for this Reel before creating the draft. If an account shows **Reconnect**, use iZop’s account connection flow for that account.
3. In ChatGPT, open the [official iZop plugin listing](https://chatgpt.com/plugins/plugin_asdk_app_6ac85cb3ec00819192f40ad78808c024), connect it, and finish sign-in in the iZop window. Open a new chat with iZop selected and ask, “List my connected accounts for the Guy kogen brand.” In Codex, use its installed iZop connection if it can list the same accounts. An MCP client that requires a server URL can use `https://www.izop.ai/api/agent/mcp` through the client’s authenticated connection flow. If the app can’t list accounts in that chat, retry the account check in regular ChatGPT with iZop selected.
4. When you’re using your own second computer, sign in as the iZop workspace owner. If an employee is preparing the post, invite them to the appropriate brand with their own account. The workspace owner must save the guide-delivery automation on the draft before publication. GitHub access and iZop access are separate. Keep GitHub, iZop, and social sign-ins in their respective apps.

## For each new Reel

1. Open the [starter prompt](starter-prompt.md) in the other chat. Attach the exact final MP4 from that computer or name the existing iZop Library asset. Have the chat check the filename and duration, and reuse the same saved draft if one already exists for this exact Reel. Uploading to iZop Library or attaching an asset to Composer is a private preparation step.
2. Save one Composer draft with the requested accounts and one shared video attached. The top line on Instagram and Facebook should tell people to **Comment VIDEO**. Use the campaign settings for the exact first lines and guide link.
3. Ask the iZop connection to save **comment-to-guide DM automation on that draft**. The owner uses the connector’s guide automation action with the exact draft ID, **VIDEO** as the whole-word keyword, and the public guide URL above. Verify that the saved settings explicitly show **Instagram and Facebook**, the keyword, and the same guide link. If the owner action is unavailable, keep the draft for review with the automation setup still pending.
4. Open the actual guide link in a signed-out or private browser window. Check that the page and the editing/scheduling guide load. Review the video, each platform’s caption, and thumbnail choices in the saved Composer preview. Make any required platform-specific audience, visibility, and synthetic media choices. Approve through the iZop review only when ready to publish or schedule.
5. After publishing, comment **VIDEO** on the live post from a separate eligible Instagram account, tap the access button in the DM, and verify the article opens. Test Facebook separately when it’s a destination. Instagram checks follow status when Meta provides it. Facebook normally asks the viewer to confirm they’re following, and may fall back to a direct link if Meta rejects the initial button. The configured trigger applies to qualifying comments on that post.

## If something is missing

| What you see | What to check |
| --- | --- |
| Wrong brand or missing accounts | Check the iZop connection and switch to the intended brand. Confirm the actual handles before editing a draft. |
| Preview says no media | Attach the selected MP4 to the existing draft and refresh the platform preview. |
| Guide automation is unavailable | Have the workspace owner open or locate the same unpublished draft and save the guide automation from their own iZop connection. |
| The DM opens a 404 | Compare the URL saved on the draft with the public guide URL above. Verify the public page before approving another post. |
| A post is already live | Check the existing post and report the missing or incorrect automation. The draft setup flow applies to unpublished drafts. |

[Campaign settings](avatar-guide.json) · [Copy-ready starter prompt](starter-prompt.md) · [iZop account connection help](https://www.izop.ai/help)
