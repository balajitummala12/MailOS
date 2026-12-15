# MailOS 3.9

Self-hosted Gmail management for a small group. MailOS combines a FastAPI backend, SQLite, a browser interface and optional AI-assisted summaries. The administrator uses DEVOURER and members get a separate assistant. Each conversation works with a selected mailbox.

## Start with sample mail

On Windows, install Python 3.12 or 3.14 and run `Install-Windows.cmd`. Open [MailOS](http://127.0.0.1:8000), create the administrator credentials and choose the sample mailbox. Use `Start-MailOS.cmd` for later launches. Keep the server on loopback for local testing. Use one worker per data directory.

## Try the assistant

| Request | Result |
| --- | --- |
| Show my latest 10 emails | Numbered messages |
| Standard summary #2 | A structured report with a verdict |
| Quick summary | A short summary of the selected message |
| Summarize my latest email | Six choices, including a custom field picker |
| DETAILS latest | Full report |
| Find emails mentioning scholarships or financial assistance | Search using education-related phrases |
| Switch | Choose a different mailbox |

Search Gmail works during an active mailbox session. Search index only covers synced mail. Relevance ranking checks a bounded number of candidates per page for selected topics. Validate important claims, deadlines and links in the original. Drafts require permission and MailOS does not automatically send mail.

## Deployment and checks

See [Operations](OPERATIONS.md), [Security](SECURITY.md), [Release status](STATUS.md) and [Changes](CHANGELOG.md). Docker and Termux support files are included. Test on your target hardware before relying on either. The Docker image runs the web service. Run backup tools from the source checkout with access to the intended data directory.

Run `python -m unittest`, `node test_views38.js`, `node test_menu39.js` and `python check_server.py` with dependencies installed. CI also defines browser checks. Test credentials are synthetic. No live Gmail account or personal profile is included.

## Chat and source actions

Enter sends a message. Shift+Enter adds a line. Copy copies the assistant text. Like toggles a private flag on that conversation turn. Pre-selection likes last only on the page. Likes never train a model. Select Open email for one match or expand Sources for several. Source numbers refer to retrieved messages for that turn. They do not prove a model's interpretation.

Use the down arrow beside the email for summaries, full details, purpose, deadlines, priority, next steps, drafting or organization. The chosen action posts in chat. Changes require confirmation. Create task uses a date you enter. Draft reply requires permission and an approved AI connection. Review & save draft only creates an unsent draft. View original in Gmail is a direct link. Previously saved 3.4 replies retain their original text and source associations.

## Search recipes

| Ask | Expected behavior |
|---|---|
| Summarize my latest email | One recent incoming message with source metadata |
| Before that, what's my recent email? | Request the incoming email preceding the last selection |
| Show internship emails with PDFs from 2024 | Combine terms, file extension and a year in your time zone |
| Only show paid ones | Add compensation keywords to the preceding search |
| Which ones are related to cybersecurity? | Further narrow the existing search |
| Explain the second one | Resolve the number on the last page of results |
| Compare these emails | Compare up to five messages in a table |
| When did this mail come? | Show Gmail's stored timestamp without AI |
| What was the first email I ever received? | Probe Gmail by date to find the earliest available incoming message |
| Analyze my entire mailbox | Progressive metadata statistics for the chosen mailbox |
| search in:anywhere | Browse the whole account including Spam and Trash |
| search from:example.org filename:pdf | Native Gmail search, including unindexed historical mail |

Use Advanced search for sender/domain, recipient, exact subject or text, Gmail label, filename, whole-message size in MB, inclusive date range, type, unread, important, starred and attachments. Dates in the form follow your configured zone, default Asia/Kolkata. Manually entered Gmail date operators have Google's own semantics. Add a question after a space, vertical bar and space to analyze the current page. Next five or more advances. Check the displayed query if natural wording produces unexpected results.

Live searches request five results for reading. Larger result sets automatically count matching IDs in pages of up to 500 while the chat remains open. The count reflects IDs returned during the walk, not an exact snapshot of a changing mailbox. The overview processes up to 12 metadata records per step, reusing the index. The worker stops advancing when you leave the chat or monitoring expires. Use Continue after selecting the mailbox again. Long-running searches may need another session. Expired Gmail cursors require a fresh search. Use Reports for the separately authorized AI analysis of indexed excerpts.

## Private configuration and publication

The app runs with defaults without the separate file. The imported profile is encrypted in the local database. Only style guidance and selected preferences are used with approved providers when AI is invoked. Identity responses are local. Keep sensitive information out of preferences and prompts. Ordinary off-topic questions recognized by the router omit email context. Like all keyword routing, this can misclassify ambiguous questions. Do not rely on it for sensitive prompts.

Publish only the clean source ZIP contents. Keep private profiles, data folders, OAuth configuration, backups and test exports out of Git. Ignore patterns are included as a precaution. A Git ignore rule cannot erase previously committed files. No GitHub upload is performed by MailOS. See STATUS.md for limitations and CHANGELOG.md for changes.


## Alternative manual upgrade

1. Stop the old server using Ctrl+C. Extract the new ZIP into a separate folder. Keep the old folder for rollback.
2. Copy the entire old MailOS/data folder into the new MailOS folder, beside app.py. Include master.key and all database files. Do this before opening the new version. Do not copy .venv. If you set MAILOS_DATA yourself, keep using that same private path instead.
3. Run Install-Windows.cmd from the new folder. Sign in with your existing credentials. If the site asks you to create a workspace, stop and check the data folder location.
4. Verify the existing account list. Start a scan on the chosen Gmail address.

## First run on Windows 11

1. Install [Python 3.14.2 or 3.12](https://www.python.org/downloads/windows/) with the Python launcher. Extract the whole ZIP into a writable private folder. Avoid synced folders.
2. Double-click **Install-Windows.cmd**. This creates a private Python environment, installs dependencies and runs tests. Leave the terminal open. If the browser opens too early, refresh [MailOS](http://127.0.0.1:8000).
3. Create DEVOURER with a fresh private password of at least 12 characters and a different keyword of at least 8 characters. No default password exists. The keyword ignores case. It is not independent MFA.
4. Open **Help**. Search for “scan”. Open Devourer and click the sample mailbox. Try count, status, then SwItCh. The sample contains six fictional messages. Test changes in the sample first.
5. In Accounts enable drafts on the sample mailbox. Open Inbox and select a message. Write a reply, save it and check Drafts. Nothing is sent. Switch themes under Settings. Sign out and back in to check persistence. A new sign-in may ask for the keyword.
6. Admin → Create or reset a member. Give the member initial credentials privately. Ask them to change both in Settings. Test in a separate browser profile. Members start without mailboxes. Accounts → Add sample mailbox. Help and Assistant show the member experience.
7. Stop with Ctrl+C. Next time use **Start-MailOS.cmd**. For owner recovery stop the service, open a terminal in this folder and run `.venv\Scripts\python recover.py`. Protect access to the host itself.

## New in MailOS 3

- **Workflows → Schedule**. Create an enabled rule, optionally using a template. Check Scheduled or manual only if it should ignore incoming messages. In Schedule choose a run date and recurrence. Set your time zone first. Due work only runs during the selected account’s 20-minute scan. Startup recovers interrupted jobs. Each pass handles up to 25 previously unprocessed matches. A global pause or a maintenance window delays background work.
- **Controls**. Admins can switch feature groups off globally or individually. Set metadata, request and token thresholds, adjust device protections, schedule maintenance and inspect job history. User data storage budgets cover newly indexed encrypted mail metadata. Attachments, logs, user settings, scans already in progress and database overhead are outside that limit.
- **Usage**. Successful calls recorded over 30 days show reported token counts. Optional input_per_million and output_per_million numeric USD fields in a provider definition enable cost estimates. Rate limits and dollar limits are different. Calls can cross a token threshold, and provider tests, unreported tokens or failed attempts may still cost money. Keep provider-side paid use disabled for the free-only requirement.
- **Tasks**. Browse by month, edit dates and check up to ten new inbox bodies per request while scanning. The app stores suggested dates. Verify dates before relying on them.
- **Files and Cleanup**. Supported Office files provide text-only excerpts. Image OCR requires Tesseract on PATH with English language data installed. Linux- or Termux-hosted OCR depends on binary availability. Low-engagement newsletter matches use current unread state.
- **Chat**. Try find DBMS, unread, attachments, oldest, latest or deadlines without an AI key. Confirm source actions directly in chat. A reply draft requires a configured provider and an enabled mailbox.
- **COVERAGE.md** gives an implementation inventory. Read STATUS.md for the test record and remaining work.

## Try the expanded tools

- **Explorer** filters mail and applies actions to selected rows. Try Pin first. Open Attachments to preview the demo text file.
- **Workflows** accepts one condition per line such as subject:review. Try Star, Category:Projects as actions and simulate before enabling. Use Rules for a single simple condition.
- **Insights** shows activity and reply candidates. Tasks → Extract dates checks indexed subjects and sample bodies. Review suggestions manually.
- **Reports** can analyze the selected index over multiple scan sessions. Chat uses a small evidence sample by default. Only choose Reports when you want every indexed message excerpt to go to the selected AI services.
- **Devices** lists sessions and trusted browsers. **Operations** gives the admin usage caps and host measurements. Blank readings mean the operating system has not supplied them.
- **Help** contains searchable instructions. Scroll the mobile navigation horizontally to reach additional sections.

## Upgrading an earlier build

Stop the old server first. Keep its original folder intact and extract this release separately. Test the new demo first. For migration use a private copy of the old data folder in the new installation before starting it. Keep the original key with its database. Additional tables are created on startup. Recheck consent, active scans and connected accounts before using real data.

## Optional real Gmail

Use a dedicated test account first. Gmail changes such as Archive, Star and Trash take effect in the real account. The app has no send endpoint. The Google permission itself is broader than the app's draft-only policy.

In [Google Cloud Console](https://console.cloud.google.com/) enable the Gmail API, configure the OAuth consent screen and allowed test users, then create a Web application OAuth client. Register the exact redirect URI `http://127.0.0.1:8000/oauth`. Google may require review for broader use. Read [Gmail scopes](https://developers.google.com/workspace/gmail/api/auth/scopes) and [Google's Workspace data rules](https://developers.google.com/workspace/workspace-api-user-data-developer-policy). Obtain any required approvals before using real third-party mail.

**New in 3.1**. Sign in as DEVOURER and open Accounts → Set up Gmail. Import the downloaded JSON directly in the page, or expand the manual fields to enter the client ID and secret. Save and continue to Google. No restart, terminal commands or AI key are needed. The host encrypts the client fields in SQLite using its local master key. Keep the JSON in a private location outside the repository. Never send it to chat. Environment variables GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET are still supported and take precedence when both are set. After setup, members use Accounts → Connect Gmail. Authorize in the browser on the same computer. For remote access the externally visible origin and OAuth redirect must match. To revoke Google access use [Google connections](https://myaccount.google.com/connections). Local disconnect removes the local authorization, not the grant at Google.

Selecting a mailbox starts a 20-minute window. Historical indexing advances by up to 30 messages per pass, roughly once a minute, interleaved with changes. A large account may take many sessions. Use Inbox → Search Gmail to query historical messages directly during a scan. Search Gmail shows 20 results per page. Leave the query blank to fetch Gmail pages directly. Use Older and Newer to browse pages. A normal indexed search only returns already synchronized messages. Automatic drafts are for new, reply-like inbox events during scans. Do not enable them before checking your provider data terms. Rules and classification are heuristic. Verify generated text and recipients in Gmail. Do not rely on MailOS for urgent deadlines.

## Reader and historical mail

Inbox → Search Gmail works during a scan and pages through 20 messages. An empty query browses the mailbox. Search index works on cached metadata. Formatted view rebuilds allowlisted markup and selected styles. Plain text uses the MIME alternative or extracted text. Use Original in Gmail for complex layouts. Preview text extracts readable content from supported files, including the first 12 PDF pages. Image text needs Tesseract. Inline images use a size budget. Very large parts, unusual MIME structures, forwarded message attachments and deeply nested files may need Gmail. Old indexed attachment lists may lack deeply nested files.

In DEVOURER or Assistant type Hi, choose a mailbox and use switch to change it. Monitoring lasts 20 minutes. Indexing resumes from the saved cursor. Try these commands.

- `find DBMS` uses Gmail search on live accounts without AI.
- `search before:2024/01/01 has:attachment` shows five matches directly from Gmail without AI.
- `search from:example@example.org | Which dates are mentioned?` shares up to five excerpts with approved providers. Type `more` immediately for the next page. This repeats the question on that page only.
- Most email questions use Gmail search on live accounts and local matching on demo data. Verify numbered source buttons before relying on answers. AI can still misinterpret or invent facts. No matching source means no AI answer.

## AI connections

Settings → AI connections. Test uses synthetic text only. Test & save requires approval and stores the token encrypted. Five slots for DEVOURER and one per member. Make first moves a connection to priority one and compacts remaining slots. The first approved mailbox provider is tried first on each request. Errors trigger fallback and can share the same data with multiple approved services. Status reflects observed responses since startup. Refresh Settings after a request.

| Service | Preset | Use |
|---|---|---|
| [Groq](https://console.groq.com/docs/quickstart) | openai/gpt-oss-120b | Analysis and drafting on eligible free accounts |
| [OpenRouter](https://openrouter.ai/docs/quickstart) | openrouter/free | Variable downstream models. Restricted routing can leave no eligible endpoint |
| [Workers AI](https://developers.cloudflare.com/workers-ai/get-started/rest-api/) | @cf/meta/llama-3.3-70b-instruct-fp8-fast | Workers Free account ID and token |
| [Gemini](https://ai.google.dev/gemini-api/docs/openai) | gemini-3.1-flash-lite | Public sample text only under [unpaid terms](https://ai.google.dev/gemini-api/terms) |

Migrated slots require renewed approval. Previous Puter, Mistral, Hack Club AI and Pollinations slots are retained for public samples only. To change services select a provider and enter its own key. Review legal eligibility, permissions, retention, Google user data requirements and provider terms before sharing anything. Leave AI off if unsure. Mail may include other people's data. Do not paste secrets, confidential text or personal details into public samples.

Use unbilled accounts with paid overages and automatic top-ups disabled. MailOS has no payment flow and cannot inspect your billing plan. All requests including tests can consume quota. Check [Groq limits](https://console.groq.com/docs/rate-limits), [OpenRouter free routing](https://openrouter.ai/openrouter/free), [Workers pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/) and [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing).

## Checks and limitations

See OPERATIONS.md and STATUS.md before deployment. Never expose this development server directly to the internet. Default binding is loopback. No accounts, data files or secrets are distributed with this package.
