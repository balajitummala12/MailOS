# MailOS 3.9 release status

Personal testing release. Search results depend on Gmail coverage, access permissions and scan state. AI responses can be wrong. External service eligibility, live OAuth flows, concurrent load, Android resource usage and browser layouts require independent testing. The included workflow defines checks rather than certifying a successful build.

## Historical notes

### MailOS 3.5 acceptance notes

This is a private test build. See the 3.5 sections of README.md and CHANGELOG.md first.

## Tested here

- Linux Python 3.12.16. The 61 Python checks cover the earlier features plus account isolation, private profile configuration, general questions, date parsing, prior-message selection, progressive reporting, actions, likes, combined filters, earlier mail and follow-up searches. External data and provider responses were simulated.
- Node syntax and simulated desktop/mobile-independent DOM checks for both roles include source disclosure, one-message actions, grouped sources, icon labels, likes and filters. Loopback passed using a local Uvicorn process and disposable data.
- A separate synthetic 3.4.1 installation was copied by the migration helper. The new instance accepted the original login and recovered the theme, account list and simulated encrypted refresh value. The real separate profile was tested in temporary state.

## Still to verify

- No live Gmail, OAuth refresh or AI provider calls. Gmail ordering, multi-page totals during incoming changes, provider behavior and model accuracy require testing. The earliest lookup uses date probes and can take about 31 requests. The preceding lookup uses second precision and can miss same-second messages. Incoming shortcuts omit Sent, Drafts, Spam and Trash. Other searches include the full available mailbox unless restricted.
- Natural-language filters, categories, likely purposes and priorities are heuristics. Search for size uses whole-message size, not a specific attachment's byte count. Search is limited to Gmail's available index. Large accounts may take multiple 20-minute windows. A source link verifies which email was retrieved, not whether an AI claim is true.
- A live Chromium layout check was unavailable in this environment. See browser_check.py for the expanded Windows Playwright smoke test. Windows 3.14.2, Docker, Termux, Android performance and sustained six-user load remain unverified.
- Keep the private profile separate from source control. The host and anyone with both the database and its key can read it. Provider style instructions can be visible to a configured provider. Settings are not a secrecy boundary for information supplied to an AI model.

## 3.5 manual checks

1. Import the profile as admin. Try the identity question signed in as admin and as a member. Check a general question has no sources.
2. On the demo mailbox ask for latest, open Sources and select the second email's arrow. Try Full details and Create task. Check like persists after refresh. Verify switch and separate history.
3. With a dedicated Gmail test account choose a past year, PDF and sender. Compare the displayed native query with Gmail. Check Next five, Only paid ones, Before that, Compare these emails, Pause and Continue.
4. Verify the selected email date and source in Gmail. Confirm Archive only on disposable test messages. Check automatic drafts are disabled unless explicitly wanted.

---

Historical 3.4.1 test notes follow.

# MailOS 3.4 test record

Private testing build. See README.md for the Windows upgrade and CHANGELOG.md for changes.

## Verified on Linux

- Python 3.12.16. All 49 unittest cases passed with temporary databases and synthetic inputs. This includes role and account isolation, draft permissions, simulated OAuth, simulated Gmail history and pagination, MIME decoding, consent, mocked service responses and fallback, migration and cache reuse.
- Node 24.24.0 syntax and view checks passed with simulated DOM and API data for both roles. These include provider controls and switching formatted and plain text.
- check_server.py passed against a real local Uvicorn process using temporary state. External services were excluded.
- A separate migration exercise created synthetic data using the original 3.3 code and signed in with 3.4 against a copy. The saved theme, mailbox count, password and decryptable fake refresh value survived. Scans stopped and the old database bytes were unchanged.
- The installed FastAPI test client emitted a deprecation warning about its httpx integration. Check future dependency upgrades in CI.

## Still to verify

- No live Google or AI calls. Model availability, free allowance, real message rendering, real provider privacy settings and Gmail refresh validity are unverified. No production credentials are included.
- Windows, Python 3.14.2, Docker, Termux, phone resource use, six concurrent live users, and visual desktop and phone layout remain unverified. Chromium was unavailable in the build environment. CI is configured but was not run here.
- Historical indexing, analysis and large-file previews have limits. Natural-language matching may miss mail. An AI citation can be wrong even if its number exists. Use Gmail search and inspect originals. Current index searches with filters may decrypt many rows.
- Storage protection and encrypted fields do not replace host security. The personal keyword is not independent MFA. Keep this build local. Never distribute data/, master.key, OAuth JSON, or backups.

## Acceptance checks

1. Verify upgrade on a private copy. Confirm users, settings, mailbox addresses and disabled draft state where expected. Do not proceed if a fresh setup screen appears unexpectedly.
2. With the usual server stopped, run the commands in OPERATIONS.md. Run browser_check.py with Playwright Chromium installed, or set MAILOS_CHROMIUM to a local Chromium executable. Check both 390 and 1366 pixel layouts.
3. Try a sample account, five themes, Hi, count, switch and a member login. Verify preview text on the first sample attachment.
4. Test one eligible provider with synthetic content and billing off. Test priority and fallback with test accounts. Verify the Usage and Settings pages. Do not enable private mail analysis until permissions and policies have been reviewed.
5. Use a dedicated test Gmail account. Check recent and old newsletters, international text, receipts, links, inline images, tables, attachments, original Gmail and plain text. Check search pagination and monitor expiry. Verify any enabled reply appears only in Drafts.
6. Before phone hosting, measure sustained RAM, temperature, battery, storage and request latency with six test profiles. Start with Eco mode and one server process. Keep a verified offline backup.
