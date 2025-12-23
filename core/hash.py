from pwdlib import PasswordHash

passwordhash = PasswordHash.recommended()


# Plain Password -> Hash Password
def hash_password(password: str):
    return passwordhash.hash(password)


# Verify user password
def verify_password(plain_password: str, hash_password: str):
    return passwordhash.verify(plain_password, hash_password)
