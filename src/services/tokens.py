from services import hasher
from services.database import get_tokens_col


tokens = []
async def init_tokens():
  global tokens
  tokens = [x["token"] async for x in get_tokens_col().find({}, { "token": 1, "_id": 0 })]


def token_hash_exists(token: str) -> bool:
  return token in tokens


def token_exists(token: str) -> bool:
  return token_hash_exists(hasher.hash(token))


async def add_token(token: str) -> bool:
  hashed_token = hasher.hash(token)
  if any(hasher.verify(it, token) for it in tokens):
    print("Matched at least one result")
    return False

  tokens.append(hashed_token)
  await get_tokens_col().insert_one({ "token": hashed_token })
  return True


async def revoke_hashed_token(hashed_token: str) -> bool:
  if not token_hash_exists(hashed_token):
    return False

  tokens.remove(hashed_token)
  await get_tokens_col().delete_one({ "token": hashed_token })
  return True