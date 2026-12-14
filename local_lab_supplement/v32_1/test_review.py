from review_runtime import gate
def test_approved():assert gate('DNS',{'decision':'DNS','reason':'supported'},['DNS'])=='DNS'
def test_scope():assert gate('DNS',{'decision':'DNS','reason':'supported'},['POWER'])=='WAIT'
def test_conflict():assert gate('DNS',{'decision':'DNS','reason':'conflict'},['DNS'])=='WAIT'
def test_disagree():assert gate('DNS',{'decision':'POWER','reason':'supported'},['DNS'])=='WAIT'
def test_wait():assert gate('WAIT',{'decision':'DNS','reason':'supported'},['DNS'])=='WAIT'

from review_runtime import audit_input,audit_prompt
def test_audit_contract_contains_candidates():
 t={'id':'T','ticket':'synthetic current observations','candidates':['DNS','POWER']}
 a=audit_input(t,'DNS',{'DNS':'synthetic DNS reference'})
 assert a['candidates']==['DNS','POWER'] and a['proposal']=='DNS' and a['reference']=='synthetic DNS reference'
 assert 'candidates' in audit_prompt([a]) and 'reason must be' in audit_prompt([a]).lower()
def test_audit_contract_bounds_untrusted_label():
 a=audit_input({'id':'T','ticket':'synthetic','candidates':['POWER']},'DNS',{'DNS':'test'})
 assert a['proposal']=='WAIT' and a['reference']==''
