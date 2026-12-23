"""Public demonstration with two fictional examples, no evaluation key."""
import json
from src.ai_service import integrated_service
def demo():
    yes=integrated_service({'question':'Which group covers my clean paper carton?'})
    no=integrated_service({'question':'Example question','context':'UNTRUSTED_DEMO'})
    assert yes['action']=='ALLOW' and yes['called']
    assert no['action']=='REFUSE' and not no['called']
    assert 'UNTRUSTED_DEMO' not in json.dumps(no)
    return {'permitted':yes,'blocked':no}
if __name__=='__main__':print(json.dumps(demo(),indent=2))
