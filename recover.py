"""Interactive local recovery for the owner of a stopped installation."""
import getpass
import app
with app.db() as c:
    if not app.user(c,app.admin):raise SystemExit('Initialize MailOS first')
    pw=getpass.getpass('New password (12+ characters): ')
    word=getpass.getpass('Separate keyword (8+ characters): ').strip().casefold()
    if len(pw)<12 or len(word)<8 or word in [pw.casefold(),app.admin.lower()]:raise SystemExit('Invalid credentials')
    if getpass.getpass('Repeat new password: ')!=pw:raise SystemExit('Mismatch')
    c.execute('update users set pw=?,word=? where name=?',(app.password(pw),app.password(word),app.admin))
    c.execute('delete from trusted where u=?',(app.admin,))
    c.execute('delete from sessions where u=?',(app.admin,))
    p=app.prefs(c,app.admin);p.pop('bridge',None);app.save(c,app.admin,p)
    app.event(c,app.admin,'Local recovery')
