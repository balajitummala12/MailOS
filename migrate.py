"""Copy a stopped MailOS installation into a fresh release, without modifying it."""
from pathlib import Path
import sqlite3,sys,os,tempfile,shutil

def migrate(folder,dest):
    source=folder/'data' if (folder/'data'/'mail.db').exists() else folder
    if not (source/'mail.db').is_file() or not (source/'master.key').is_file():
        raise ValueError('Select the old MailOS folder that contains data/mail.db and data/master.key.')
    if dest.exists():raise ValueError('This release already has data. Extract into a new folder first.')
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        out=Path(tmp)/'copy'
        out.mkdir()
        for f in [source/'master.key',*source.glob('*.mos')]:
            shutil.copy2(f,out/f.name)
        old=sqlite3.connect((source/'mail.db').resolve().as_uri()+'?mode=ro',uri=True)
        new=sqlite3.connect(out/'mail.db')
        try:
            old.backup(new)
            if new.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError('Copied data failed the integrity check')
            new.execute('update accounts set until=0')
            new.execute('delete from sessions')
            new.commit()
        finally:
            new.close();old.close()
        out.rename(dest)

if __name__=='__main__':
    if os.environ.get('MAILOS_DATA'):sys.exit('A custom MAILOS_DATA folder is already configured. Stop the old app and run Install-Windows.cmd instead.')
    from tkinter import Tk,filedialog
    window=Tk();window.withdraw()
    chosen=filedialog.askdirectory(title='Select previous MailOS folder')
    window.destroy()
    if not chosen:sys.exit('Cancelled')
    try:migrate(Path(chosen),Path(__file__).resolve().parent/'data')
    except Exception as exc:sys.exit(str(exc))
    print('Copied successfully. Sign in again and select your mailbox.')
