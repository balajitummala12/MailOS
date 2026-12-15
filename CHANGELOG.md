# MailOS 3.9

- Added six summary choices, direct Quick and Standard commands, a custom checklist and responsive cards.
- Improved month ranges, internship and scholarship searches, and page-level evidence ranking.
- Included earlier 3.6 through 3.8.1 work on conversation routing, priority review, full mailbox scans and DETAILS.
- Added public-safe attribution, test coverage, publication exclusions and security documentation.

## MailOS 3.5

- Added conversation.py for Gmail retrieval, time zone handling, categories, purpose, numbered selection, date probes, follow-up filters, draft permission checks and chat actions. Updated Docker's file list. Reused current SQLite tables and encrypted preferences.
- Added direct historical Gmail search, inclusive date controls, matching ID counts, metadata overview, manual continuation after expiry, demo filters and the comparison table. Kept Reports and the 20-minute scan timer.
- Replaced prior AI answer text in provider context with the selected source excerpts. Retrieval now resolves earlier messages and numbered references before inference. Historic conversation text stays unchanged.
- Redesigned chat around a centered responsive conversation, quick prompts, a sticky multiline composer, keyboard shortcuts and an in-progress state. Replaced visible regenerate and copy labels with icon-only copy and like controls. Existing theme selection persists.
- Added a single-message Open email control, grouped Sources, individual action menus, task creation, copy feedback, local likes and confirmation before changing mail. Replies can be reviewed and saved as drafts only.
- Added administrator profile import and removal, optional display preferences, voice modes and sliders. Identity replies are local. Standalone questions use a separate prompt with no email excerpts. Added ignore patterns for private files.
- Updated Help, README, test notes, Node rendering checks, Playwright smoke checks and Python regression coverage. No new runtime dependencies or new database schema.


# MailOS 3.4.1

Shorter chat and reader summaries, inline emphasis, lists, offer codes and clickable source numbers. More useful count and status replies. Fewer buttons for basic commands. Updated Help, Node formatting checks and provider prompt tests. No database changes.

# MailOS 3.4 • changes from 3.3

## Provider routing

- Added Groq GPT-OSS 120B, OpenRouter Free and Gemini Flash-Lite. Updated Workers AI to Llama 3.3 70B FP8 Fast. Provider links and model notes appear beside each selector.
- Restricted new connections to these four presets. Retained old keys in encrypted preferences. Existing Puter, Mistral, Hack Club AI and Pollinations slots remain available for tests and public samples. They and Gemini are excluded from mailbox processing. Review and approve migrated keys before use.
- Added admin priority promotion and slot renumbering, connection-specific session status, last successful provider, explicit approval and a separate public-sample action. Kept five admin slots and one per member. Recheck current approval before fallback.
- Added per-slot failure summaries, model and response errors, token format checks, and handling for unreadable service responses. OpenRouter requests zero prompt and completion pricing and denies data collection. Billing settings remain the account owner's responsibility.

## Reading and inbox

- Added a safe subset of layout and text styles, CTA links, table presentation, semantic blocks, text direction and better mobile wrapping. External images remain blocked. Fixed unfinished ignored sections, escaped HTML documents, inline named bodies, encoded headers, HTML charset hints, UTF-16 and escaped Content-ID references. Limited deep markup and repeated embedded image output.
- Increased attachment discovery depth on new indexes. Added inline text preview controls with the existing document extraction and optional OCR. Kept original downloads, dual views and Gmail link.
- Added contact-list selection and unread markers, sticky desktop inbox, mobile-sized reader controls, action icons, an accessible request indicator, and updated Help. Preserved theme names and preferences.

## Assistant and resource use

- Added paginated Gmail chat search with optional question, local result lists, numbered references, excerpt dates, follow-up retrieval, empty-result handling and rejection of out-of-range numeric citations. Draft-related chat requests check mailbox permission. Kept case-insensitive switching and per-mailbox history.
- Reduced local ranking work for recency requests, bounded oldest-message selection and recent context. Applied SQL pagination to unfiltered inbox pages. Added encrypted five-minute in-memory caches scoped to each connection for short-lived access tokens and bodies. Payload budgets are 256 KiB and 6 MiB respectively.
- Skip redundant refreshes within a history page and avoid idle storage scans. Recheck session time before processing another history item. Retained scan checkpoints, 20-minute sessions and worker limits.

## Installation and verification

- Refuse startup with an existing database and absent or mismatched key. Retained the copy-only migration, added a backup reminder, and prefer Python 3.14 in the Windows installer. No schema conversion or added runtime dependency.
- Expanded CI to Python 3.12 and 3.14.2 on Windows and Linux. Expanded browser checks for previews and provider controls, added support for MAILOS_CHROMIUM, and extended Node checks for both roles and reading modes.
- Updated synthetic provider fixtures and consent checks. Added test_release.py covering the reader, caches, privacy, routing, history, citations and migration. Updated README, status and checklist context.
