from sqlalchemy import select
from app.db import Batch,Raw,Session

def test_ingest(client):
    assert client.get('/health').json()=={'status':'ok'}
    r=client.post('/import',data={'sample':'true'})
    assert r.status_code==200
    bid=int(r.history[0].headers['location'].split('=')[-1])
    with Session() as db:
        rows=db.scalars(select(Raw).filter_by(batch=bid).order_by(Raw.number)).all()
        assert len(rows)==187 and rows[1].fields['city']=='Fort Worth '
    client.post('/import',files={'file':('bad.csv',b'id,name\n1,x')})
    with Session() as db:
        b=db.get(Batch,bid)
        assert b.state=='completed'
        failed=db.scalar(select(Batch).filter_by(owner=b.owner,state='failed'))
        assert 'Missing headers' in failed.error
        assert not db.scalar(select(Raw.id).filter_by(batch=failed.id))
