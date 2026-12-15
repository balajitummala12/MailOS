"""Offline encrypted snapshot and recovery. Stop the application before use."""
import getpass,os,sqlite3,tempfile,sys,hashlib,base64
from pathlib import Path
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
def derive(password,salt):
    return hashlib.pbkdf2_hmac('sha256',password.encode(),salt,600000)
def export(root,target,password):
    if len(password)<16:raise ValueError('Choose a passphrase with 16+ characters')
    salt=os.urandom(16);cipher=AESGCM(derive(password,salt))
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        path=Path(tmp)/'copy.db'
        c=sqlite3.connect(root/'mail.db');out=sqlite3.connect(path)
        try:
            c.backup(out)
            out.execute('delete from sessions');out.execute('delete from trusted')
            out.commit()
        finally:c.close();out.close()
        with path.open('rb') as src,target.open('xb') as dst:
            dst.write(b'MOS2'+salt)
            for n in range(100000):
                block=(root/'master.key').read_bytes() if n==0 else src.read(1048576)
                data=cipher.encrypt(n.to_bytes(12,'big'),block,b'MOS2')
                dst.write(len(data).to_bytes(4,'big')+data)
                if not block:return
def restore(src,dest,password):
    if dest.exists():raise ValueError('Use a new directory')
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp,src.open('rb') as inp:
        if inp.read(4)!=b'MOS2':raise ValueError('Wrong backup format')
        cipher=AESGCM(derive(password,inp.read(16)))
        folder=Path(tmp)/'out';folder.mkdir(mode=0o700)
        with (folder/'mail.db').open('wb') as out:
            for n in range(100000):
                size=int.from_bytes(inp.read(4),'big')
                if not 16<=size<=1048592:raise ValueError('Truncated backup')
                block=cipher.decrypt(n.to_bytes(12,'big'),inp.read(size),b'MOS2')
                if n==0:
                    Fernet(block);(folder/'master.key').write_bytes(block);(folder/'master.key').chmod(0o600)
                elif block:out.write(block)
                else:break
            else:raise ValueError('Invalid backup size')
        c=sqlite3.connect(folder/'mail.db')
        try:
            if c.execute('pragma integrity_check').fetchone()[0]!='ok':raise ValueError('Bad database')
            c.execute('update accounts set until=0');c.execute('delete from reports')
            box=Fernet((folder/'master.key').read_bytes())
            import json
            for name,v in c.execute('select name,prefs from users').fetchall():
                p=json.loads(box.decrypt(v.encode()));p.pop('bridge',None)
                c.execute('update users set prefs=? where name=?',(box.encrypt(json.dumps(p).encode()).decode(),name))
            c.commit()
        finally:c.close()
        folder.rename(dest)
if __name__=='__main__':
    if len(sys.argv)<3:raise SystemExit('vault.py export file.mos2 OR vault.py restore file.mos2 new_folder')
    pw=getpass.getpass('Private backup passphrase: ')
    if sys.argv[1]=='export':
        if pw!=getpass.getpass('Confirm passphrase: '):raise SystemExit('Mismatch')
        export(Path(os.getenv('MAILOS_DATA',Path(__file__).parent/'data')),Path(sys.argv[2]),pw)
    elif sys.argv[1]=='restore':restore(Path(sys.argv[2]),Path(sys.argv[3]),pw)
