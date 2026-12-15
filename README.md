![MailOS 3.9 — Search mail, review sources and draft replies](docs/media/mailos.gif)

# MailOS

**This is a basic version of MailOS. It’s still under development.** I’m working on search accuracy, summaries and follow-up questions. Try the sample mailbox first, and check important details against the original email.

I built MailOS to manage multiple Gmail accounts from one place. It runs on your computer, and you choose which mailbox to work with.

## What you can do

- Search by sender, subject, date or attachment, including older mail in Gmail.
- Read formatted emails or switch to plain text.
- Ask for a short summary, a detailed breakdown or just the fields you need.
- Star or archive messages, create tasks and prepare replies. MailOS saves drafts and never sends them automatically.

## Try it on Windows

You’ll need [Python 3.12 or 3.14](https://www.python.org/downloads/windows/) and [Git](https://git-scm.com/downloads/win). You can try the demo without a Gmail account or an AI key.

Open PowerShell and run these commands.

```powershell
git clone https://github.com/balajitummala12/MailOS.git
Set-Location MailOS
.\Install-Windows.cmd
```

1. Keep PowerShell open and visit [MailOS on your computer](http://127.0.0.1:8000).
2. Create your administrator login and choose a separate security keyword.
3. Open **DEVOURER**, the admin assistant, and select **campus@example.test**.
4. Type `search internship`. Open **DevOps internship shortlist**, then try `Standard summary #1` to compare the summary with the original.

Press **Ctrl+C** to stop MailOS. Next time, open **Start-MailOS.cmd** in the project folder.

## Connect your own Gmail

Follow the [Gmail setup guide](GUIDE.md#optional-real-gmail), then go to **Accounts → Set up Gmail**. Archiving or starring a message changes it in Gmail too.

AI is optional. If you enable it, the provider you approve may receive relevant email content. Keep your database, encryption key and Google credentials private.

[Full guide](GUIDE.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)
