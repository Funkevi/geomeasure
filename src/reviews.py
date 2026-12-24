"""Append-only section notes. No geometry or elevation edits."""
from pilot import safe
import sqlite3,re,contextlib
@contextlib.contextmanager
def store(pair,db):
    """One write transaction on a checked local database. Any error leaves it unchanged."""
    if not re.fullmatch('[a-f0-9]{16}',pair):raise ValueError('pair')
    for suffix in ('','-journal','-shm','-wal'):safe(db+suffix)
    with contextlib.closing(sqlite3.connect(safe(db),timeout=2)) as con,con:
        con.row_factory=sqlite3.Row
        con.execute('pragma foreign_keys=on')
        con.execute('pragma temp_store=memory')
        if con.execute('pragma user_version').fetchone()[0] not in (0,1):raise ValueError('schema')
        con.execute('begin immediate')
        con.execute('pragma user_version=1')
        yield con
def review(pair,edit=None,db='runtime/reviews.sqlite'):
    with store(pair,db) as con:
        con.execute('create table if not exists pairs(id text primary key)')
        con.execute("""create table if not exists notes(
            pair text references pairs(id), rev integer not null check(rev>0),
            section integer not null check(section between 0 and 511),
            author text not null, note text not null, action text not null,
            stamp text default current_timestamp, primary key(pair,rev))""")
        con.execute('insert or ignore into pairs values(?)',(pair,))
        def latest():
            return [dict(r) for r in con.execute('select rev,section,author,note,action,stamp from notes where pair=? order by rev desc limit 50',(pair,))]
        rows=latest()
        rev=rows[0]['rev'] if rows else 0
        if edit is not None:
            if set(edit)!={'rev','section','author','note','action'} or type(edit['rev'])!=int or type(edit['section'])!=int:raise ValueError('format')
            if edit['rev']!=rev:return dict(rows=rows,error='Newer revision found. Check history and retry.')
            author=edit['author'].strip()
            action=edit['action']
            note=edit['note'].strip()
            section=edit['section']
            if not 0<=section<512 or not 1<=len(author)<=60 or action not in ('save','undo'):raise ValueError('invalid')
            if action=='undo':
                if not rows or rows[0]['action']=='undo':raise ValueError('no undo')
                section=rows[0]['section']
                note='Undo revision '+str(rev)
            if not 1<=len(note)<=600:raise ValueError('empty')
            con.execute('insert into notes(pair,rev,section,author,note,action) values(?,?,?,?,?,?)',(pair,rev+1,section,author,note,action))
            rows=latest()
        return dict(rows=rows)

