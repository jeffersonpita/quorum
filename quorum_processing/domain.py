from dataclasses import dataclass

SUPPORTED_VOTE = 1
OPPOSED_VOTE = 2


@dataclass(frozen=True)
class Legislator:
    id: int
    name: str


@dataclass(frozen=True)
class Bill:
    id: int
    title: str
    sponsor_id: int | None


@dataclass(frozen=True)
class VoteResult:
    legislator_id: int
    vote_id: int
    vote_type: int
