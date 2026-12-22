"""Index local archives as text only."""
from pathlib import Path
import sqlite3, sys, re, zipfile

root=Path(__file__).resolve().parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent
out=root/'rookvision'/'knowledge.sqlite'
tmp=out.with_suffix('.new')
tmp.unlink(missing_ok=True)
db=sqlite3.connect(tmp)
db.execute('create virtual table docs using fts5(title, path, body, origin UNINDEXED, tokenize="porter unicode61")')
for name,kind,pattern in [
    ('blender-manual','Manual',r'^manual/.*\.rst$'),
    ('blender_mcp','Python API',r'^mcp/blmcp/data/api/.*\.rst$'),
    ('blender','Python example',r'^scripts/templates_py/.*\.py$'),
    ('blender-mcp-server','Recipes',r'^docs/.*recipes.*\.md$')]:
    with zipfile.ZipFile(source/(name+'-main.zip')) as z:
        count=0
        for n in z.namelist():
            path=n.partition('/')[2]
            if path in ('LICENSE','doc/license/GPL-license.txt'):
                (root/'licenses'/(name+'.txt')).write_bytes(z.read(n))
            if not re.match(pattern,path):continue
            body=z.read(n).decode('utf8',errors='replace').strip()
            if not body:continue
            title=Path(path).stem.replace('_',' ')
            if kind=='Manual':
                m=re.search(r'^([A-Za-z0-9][^\n]{1,100})\n[=*\-#]{3,}\s*$',body,re.M)
                if m:title=m[1]
            if path.endswith('.rst'):
                body=re.sub(r'(?m)^\s*(?:\.\. (?:index|figure|image|toctree|_.*?)(?:::|:).*|:(?:align|alt|width|class|scale|height|maxdepth):.*|[=*\-#^~]{3,})$','',body)
                body=re.sub(r':[\w:]+:\x60([^\x60]+)\x60',r'\1',body)
                body=re.sub(r' <[/#][^>]*>','',body).replace('**','').replace(chr(96)*2,'')
                body=re.sub(r'\n\s*\n','\n\n',body).strip()
            if body:
                db.execute('insert into docs values(?,?,?,?)',(title,path,body,kind))
                count+=1
        print(kind,count,flush=True)
db.execute("insert into docs(docs) values('optimize')")
db.commit()
db.close()
tmp.replace(out)
