<p align="center">
  <img src="docs/media/mailos.gif" alt="MailOS 3.9 — Self-hosted Gmail search, source review and reply drafts" width="100%">
</p>

<p align="center">
  <a href="#try-the-demo"><b>Try the demo</b></a>　·　
  <a href="#search-and-summarize">Search &amp; summarize</a>　·　
  <a href="#under-the-hood">Architecture</a>　·　
  <a href="GUIDE.md">Setup guide</a>　·　
  <a href="SECURITY.md">Security</a>
</p>

# MailOS

A self-hosted Gmail workspace for small groups. Search a selected mailbox, open the email behind an answer, and prepare a draft for review. **MailOS has no send endpoint.** You decide what goes out in Gmail.

The administrator chats with **DEVOURER**. Members have their own assistant, connected accounts and preferences. You can explore the interface with six fictional campus emails before connecting Google or choosing an AI provider.

## Try the demo

On Windows, install [Python](https://www.python.org/downloads/windows/) and Git. From PowerShell, run the following commands in a folder where you want to keep the project.

```powershell
git clone https://github.com/balajitummala12/MailOS.git
Set-Location MailOS
.\Install-Windows.cmd
```

The installer creates a virtual environment, installs dependencies and runs the Python tests. Open [MailOS on localhost](http://127.0.0.1:8000), create your administrator credentials and select **campus@example.test** in DEVOURER.

> [!TIP]
> Try `search internship` and open **DevOps internship shortlist**. The fictional Cloud Club message asks about a Monday interview. Compare the original with `Standard summary #1`. This is a useful check that the assistant stayed on the right message.

Press **Ctrl+C** to stop the server. Use `Start-MailOS.cmd` next time.

## Search and summarize

| Try in chat | What to look for |
| --- | --- |
| `Show my latest 10 emails` | Numbered messages from the selected account, up to the available count |
| `Standard summary #2` | A structured report on the second result, with a recommendation |
| `Quick summary` | A shorter take on the selected email |
| `Summarize my latest email` | A choice of Quick, Standard, Full DETAILS, Action items, Dates & money, or Custom |
| `search from:example.org filename:pdf` | A Gmail filter for sender domain and attachment type |
| `switch` | The account picker |

**Search index** covers mail already synced to SQLite. **Search Gmail** can reach older messages during an active mailbox session. Selecting a mailbox starts a 20-minute monitoring window. Large mailboxes can take multiple sessions to index.

<details>
<summary><b>What counts as a match?</b></summary>

For selected topics such as internships and scholarships, MailOS ranks results within a page using subjects, filenames and a bounded body check. It checks up to five candidate bodies per page. A keyword match alone cannot tell you whether an opportunity is genuine, open or relevant to you.

Use the source button to check the actual email before relying on a deadline, price or eligibility condition. Full mailbox scans are a separate operation.

</details>

<details>
<summary><b>Which information leaves the host?</b></summary>

Gmail connections use Google OAuth. Optional AI features can share relevant content with approved external providers. Review the consent text in Settings before enabling a slot. Provider access, availability and quotas vary. Basic filtering and the sample mailbox work without an AI key.

Automatic reply drafts require per-account permission. When enabled, eligible mail can be sent to an approved provider for drafting during a scan. Actions such as archiving and starring can change a real mailbox.

</details>

## Under the hood

```mermaid
flowchart LR
    UI["Browser"] --> API["FastAPI"]
    API --> DB[("SQLite")]
    API --> G["Gmail API"]
    API -. "Optional, with consent" .-> AI["AI provider"]
```

| Inside the repo | Responsibility |
| --- | --- |
| [app.py](app.py) | Sessions, mailbox access, Gmail integration and provider routing |
| [conversation.py](conversation.py) | Chat commands, source selection and summary formats |
| [search_engine.py](search_engine.py) · [priority_engine.py](priority_engine.py) | Mailbox scans, filtering and priority estimates |
| [reader.py](reader.py) | MIME decoding and email rendering |
| [index.html](index.html) · [app.js](app.js) | Browser interface with Nebula, Frost, Matrix, Inferno and Abyss themes |

> [!IMPORTANT]
> Keep the database, master key, OAuth files and backups out of Git. Selected fields are encrypted, but some metadata remains readable on disk. Run one worker per data directory. Use sample mail first and read the [security notes](SECURITY.md) before connecting a personal account.

## Development

[View CI runs](https://github.com/balajitummala12/MailOS/actions/workflows/test.yml) · [Workflow](.github/workflows/test.yml) · [Release status](STATUS.md) · [Changelog](CHANGELOG.md)

With the virtual environment active and Node.js installed, run these checks from the repository root. Stop the local server before the loopback check.

```shell
python -m unittest
node test_views38.js
node test_menu39.js
python check_server.py
```

The tests use simulated data. Live provider behavior, concurrent load and performance on Android hardware need separate validation. See [Operations](OPERATIONS.md) for Docker, Termux and backup instructions.

<p align="center"><a href="#mailos">Back to top ↑</a>　·　<a href="docs/media/mailos.png">Static banner</a></p>
