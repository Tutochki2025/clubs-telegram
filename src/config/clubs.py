import os
from dataclasses import dataclass

import json5
from config import settings
from services.database import get_clubs_col

"""
import numpy as np

from config.ai import AI
"""


@dataclass(kw_only=True)
class Club:
  name: str
  leader: str
  description: str
  link: str
  is_owned: bool


clubs = {}
async def init_clubs():
  async for obj in get_clubs_col().find({}):
    club = Club(
      name=obj["name"],
      leader=obj["leader"],
      description=obj["description"],
      link=obj["link"],
      is_owned=obj["is_owned"],
    )

    clubs[obj["key"]] = club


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