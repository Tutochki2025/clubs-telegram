from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError

_hasher = PasswordHasher()
def hash(text: str):
  return _hasher.hash(text)

def verify(original: str, against: str):
  try:
    if _hasher.verify(original, against):
      return True
  except (VerifyMismatchError, VerificationError, InvalidHashError):
    return False