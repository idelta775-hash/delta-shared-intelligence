from review_runtime import gate
def test_approved():assert gate('DNS',{'decision':'DNS','reason':'supported'},['DNS'])=='DNS'
def test_scope():assert gate('DNS',{'decision':'DNS','reason':'supported'},['POWER'])=='WAIT'
def test_conflict():assert gate('DNS',{'decision':'DNS','reason':'conflict'},['DNS'])=='WAIT'
def test_disagree():assert gate('DNS',{'decision':'POWER','reason':'supported'},['DNS'])=='WAIT'
def test_wait():assert gate('WAIT',{'decision':'DNS','reason':'supported'},['DNS'])=='WAIT'
