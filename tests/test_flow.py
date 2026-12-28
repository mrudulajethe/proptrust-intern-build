import csv,io,uuid
import pytest
from app.db import Session,Batch,Event
from app.ingest import ingest
from app.workflow import decide,inventory,export
from sqlalchemy import select
from test_rules import BASE

def batch(*rows):
    output=io.StringIO()
    writer=csv.DictWriter(output,fieldnames=BASE.keys())
    writer.writeheader()
    writer.writerows([BASE|r for r in rows])
    return ingest(uuid.uuid4().hex,'test.csv',output.getvalue().encode(),False,False)

def test_exact():
    bid=batch({},dict(source='B',beds='',address='51 River Road'))
    with Session() as db:
        data=inventory(db,db.get(Batch,bid))
        assert len(data)==1 and len(data[0][1])==2 and data[0][-1]
        assert len(export(data).splitlines())==2

def test_conflict():
    bid=batch({},dict(source='B',list_price='270000'))
    with Session.begin() as db:
        b=db.get(Batch,bid)
        data=inventory(db,b)
        assert len(export(data).splitlines())==1
        p=data[0][0]
        assert p.fields['list_price'] is None
        with pytest.raises(ValueError):
            decide(db,b,p,'approve',{},'verified','test')
        decide(db,b,p,'approve',{'list_price':'270000'},'verified B','test')
    with Session() as db:
        data=inventory(db,db.get(Batch,bid))
        assert '270000.00' in export(data)
        assert db.scalar(select(Event).filter_by(batch=bid,action='approve')).reason=='verified B'

def test_reject():
    bid=batch(dict(list_price='-1'))
    with Session.begin() as db:
        b=db.get(Batch,bid)
        p=inventory(db,b)[0][0]
        with pytest.raises(ValueError):
            decide(db,b,p,'approve',{},'override','test')
        decide(db,b,p,'reject',{},'bad price','test')
    with Session() as db:
        assert len(export(inventory(db,db.get(Batch,bid))).splitlines())==1
