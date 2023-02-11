from typing import Optional, List

from pydantic import BaseModel



class Poll(BaseModel):

    name: str
    totalvotes: int = 0
    title: str

class NumplayersPollResult(BaseModel):
    numplayers: str
    best: int = 0
    recommended: int = 0
    not_recommended: int = 0

class SuggestedNumplayersPoll(Poll):
    # TODO: avoid using lists, maybe use dicts for efficient access ?
    results: List[NumplayersPollResult]


class PollResult(BaseModel):
    value: str
    numvotes: int


class SuggestedPlayerAgePoll(Poll):
    results: List[PollResult]


class LanguageDependencePollResult(PollResult):
    level: int

class LanguageDependencePoll(Poll):
    results: List[LanguageDependencePollResult]

