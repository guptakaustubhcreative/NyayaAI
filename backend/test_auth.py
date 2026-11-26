from auth import digest, token_hash

def test_password_hash():
    assert digest('password123','ab'*16)==digest('password123','ab'*16)
    assert digest('password123','ab'*16)!=digest('password124','ab'*16)
    assert digest('password123','ab'*16)!=digest('password123','ac'*16)

def test_token_hash():
    assert len(token_hash('test'))==64
