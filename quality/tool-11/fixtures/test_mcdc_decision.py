from mcdc_decision import approve

def test_true_and_b():
    assert approve(True, True, True) == 'approve'

def test_not_c_and_b():
    assert approve(False, True, False) == 'approve'

def test_deny():
    assert approve(False, False, True) == 'deny'
