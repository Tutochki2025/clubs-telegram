from dataclasses import dataclass

from services.database import get_clubs_col

# import numpy as np

# from config.ai import AI


@dataclass(kw_only=True)
class Club:
  key: str
  name: str
  leader: str
  description: str
  link: str
  owner: int | None
  monitored_by: set[int]


  async def update_owner(self, user_id: int):
    self.owner = user_id
    await get_clubs_col().update_one({ "key": self.key }, { "$set": { "owner": user_id } })

  async def change_name(self, name: str):
    self.name = name
    await get_clubs_col().update_one({ "key": self.key }, { "$set": { "name": name } })

  async def change_leader(self, leader: str):
    self.leader = leader
    await get_clubs_col().update_one({ "key": self.key }, { "$set": { "leader": leader } })

  async def change_description(self, description: str):
    self.description = description
    await get_clubs_col().update_one({ "key": self.key }, { "$set": { "description": description } })

  async def change_link(self, link: str):
    self.link = link
    await get_clubs_col().update_one({ "key": self.key }, { "$set": { "link": link } })

  async def start_monitoring(self, user_id: int):
    if user_id in self.monitored_by:
      return False

    self.monitored_by.add(user_id)
    await get_clubs_col().update_one({ "key": self.key }, { "$addToSet": { "monitored_by": user_id } })
    return True

  async def stop_monitoring(self, user_id: int):
    if user_id not in self.monitored_by:
      return False

    self.monitored_by.remove(user_id)
    await get_clubs_col().update_one({ "key": self.key }, { "$pull": { "monitored_by": user_id } })
    return True


clubs = {}
async def init_clubs():
  async for obj in get_clubs_col().find({}):
    owner = obj["owner"]
    if owner == 0:
      owner = None

    key = obj["key"]

    club = Club(
      key=key,
      name=obj["name"],
      leader=obj["leader"],
      description=obj["description"],
      link=obj["link"],
      owner=owner,
      monitored_by=set(obj.get("monitored_by", []))
    )

    clubs[key] = club


"""
def embeds(text: str):
  return np.array(
    AI.embeddings.create(
      model="text-embedding-3-large",
      input=text
    ).data[0].embedding
  )

club_embeddings = {}
for key, club in clubs.items():
  club_embeddings[key] = embeds(club.description + " " + club.name)


def find_matching(user_msg: str, top_k=5):
  user_vec = embeds(user_msg)
  scores = []

  for key, vec in club_embeddings.items():
    sim = np.dot(user_vec, vec) / (np.linalg.norm(user_vec) * np.linalg.norm(vec))
    scores.append((sim, clubs[key]))

  return [club for _, club in sorted(scores, key=lambda x: x[0], reverse=True)[:top_k]]
"""