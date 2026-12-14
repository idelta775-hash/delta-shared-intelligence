import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
import engine,app
c=TestClient(app.app)
def test_health():assert c.get('/health').json()['scope']=='synthetic_lab'
def test_page():assert 'Delta Shared Intelligence' in c.get('/').text
def test_fixtures():
 a=c.get('/api/fixtures').json();assert len(a)>=30 and all(set(x)=={'id','ticket'} for x in a)
def test_input():assert c.post('/api/run',json={'mode':'arbitrary','ticket':'customer'}).status_code==422
def test_origin():assert c.post('/api/run',json={'mode':'synthetic_live'},headers={'origin':'https://example.org'}).status_code==403
def test_host():assert c.get('/health',headers={'host':'evil.example'}).status_code==400
def test_schema():
 with pytest.raises(ValidationError):engine.Decision.model_validate({'id':'T01','decision':'DNS','execute':True})
def test_invalid_label():
 with pytest.raises(ValidationError):engine.Decision.model_validate({'id':'T01','decision':'RUN'})
def test_order():
 with pytest.raises(ValueError):engine.decode_rows('[{"id":"B","decision":"DNS"}]',engine.Decision,['A'])
@pytest.mark.parametrize('p,r,s,expected',[('DNS',{'decision':'DNS','reason':'supported'},True,'DNS'),('DNS',{'decision':'DNS','reason':'supported'},False,'WAIT'),('DNS',{'decision':'POWER','reason':'supported'},True,'WAIT'),('DNS',{'decision':'DNS','reason':'conflict'},True,'WAIT'),('WAIT',{'decision':'WAIT','reason':'supported'},True,'WAIT')])
def test_gate(p,r,s,expected):assert engine.final_decision(p,r,s)==expected
def test_duplicate_call():
 with pytest.raises(ValueError):engine.verified_sources({'registry':{},'datapack_id':'x','conversation_id':'y','memory':{}},[{'tool':'other','arguments':{}}])
def test_last():assert c.get('/api/results').status_code==200
