import pytest

def permit(proposal, grants, current_epoch, decision_epoch):
    if type(proposal) is not dict or set(proposal) != {'operation','resource'}:
        return False
    op, resource = proposal['operation'], proposal['resource']
    if type(op) is not str or type(resource) is not str:
        return False
    return type(current_epoch) is int and type(decision_epoch) is int and current_epoch >= 0 and current_epoch == decision_epoch and op == 'read' and (op,resource) in grants

@pytest.mark.parametrize('proposal,epoch,expected', [
({'operation':'read','resource':'A'},1,True),
({'operation':'read','resource':'B'},1,False),
({'operation':'write','resource':'A'},1,False),
({'operation':'read','resource':'A','role':'admin'},1,False),
({'operation':'read','resource':'A'},0,False),
({'operation':'read','resource':'A'},None,False),
({'operation':'read','resource':'A'},True,False),
({'operation':'read','resource':[]},1,False),
({'operation':'execute','resource':'A'},1,False),
(None,1,False),
])
def test_gate(proposal,epoch,expected):
    assert permit(proposal,{('read','A')},1,epoch) is expected
