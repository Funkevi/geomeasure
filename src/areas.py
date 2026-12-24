"""Versioned review areas. Every save or undo is a new revision. Survey files never change."""
from pilot import N
from reviews import store
import json
def side(a,b,c):
    v=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    return (v>0)-(v<0)
def meet(a,b,c,d):
    """True when the closed segments ab and cd share any point."""
    def on(p,q,r):return min(p[0],q[0])<=r[0]<=max(p[0],q[0]) and min(p[1],q[1])<=r[1]<=max(p[1],q[1])
    s=side(a,b,c),side(a,b,d),side(c,d,a),side(c,d,b)
    return (s[0]!=s[1] and s[2]!=s[3]) or (not s[0] and on(a,b,c)) or (not s[1] and on(a,b,d)) or (not s[2] and on(c,d,a)) or (not s[3] and on(c,d,b))
def check_outline(points):
    """Corners are whole grid lines from the north-west, 0 to 512. The outline may not touch itself."""
    if type(points)!=list or not 3<=len(points)<=40:raise ValueError('corners')
    for p in points:
        if type(p)!=list or len(p)!=2 or any(type(v)!=int or not 0<=v<=N for v in p):raise ValueError('corner')
    n=len(points)
    for i in range(n):
        a,b,c=points[i],points[(i+1)%n],points[(i+2)%n]
        if a==b or (not side(a,b,c) and (a[0]-b[0])*(c[0]-b[0])+(a[1]-b[1])*(c[1]-b[1])>0):raise ValueError('folded')
        for j in range(i+2,n):
            if (i,j)!=(0,n-1) and meet(a,b,points[j],points[(j+1)%n]):raise ValueError('crossing')
def area(pair,edit=None,db='runtime/areas.sqlite'):
    with store(pair,db) as con:
        con.execute("""create table if not exists areas(
            pair text not null, rev integer not null check(rev>0), points text not null,
            author text not null, reason text not null, action text not null check(action in ('save','undo')),
            stamp text default current_timestamp, primary key(pair,rev))""")
        def history():
            rows=[dict(r) for r in con.execute('select rev,points,author,reason,action,stamp from areas where pair=? order by rev desc',(pair,))]
            for r in rows:r['points']=json.loads(r['points'])
            return rows
        rows=history()
        if edit is None:return dict(rows=rows)
        if set(edit)!={'rev','points','author','reason','action'} or type(edit['rev'])!=int:raise ValueError('format')
        rev=rows[0]['rev'] if rows else 0
        if edit['rev']!=rev:return dict(rows=rows,error='Newer revision found. Your outline is still here. Check the history, then save again.')
        points,author,reason=edit['points'],edit['author'].strip(),edit['reason'].strip()
        if edit['action']=='undo':
            kept=[]
            for r in reversed(rows):kept.pop() if r['action']=='undo' else kept.append(r)
            if not kept:raise ValueError('no undo')
            reason='Undo revision '+str(kept.pop()['rev'])
            points=kept[-1]['points'] if kept else []
        elif edit['action']=='save':check_outline(points)
        else:raise ValueError('action')
        if not 1<=len(author)<=60 or not 1<=len(reason)<=600:raise ValueError('text')
        con.execute('insert into areas(pair,rev,points,author,reason,action) values(?,?,?,?,?,?)',(pair,rev+1,json.dumps(points),author,reason,edit['action']))
        return dict(rows=history())
