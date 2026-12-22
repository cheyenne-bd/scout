"""The shape of the market data and of every AI reply. Anything that doesn't fit is rejected."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Review(Strict):
    id: str
    text: str


class Item(Strict):
    id: str
    name: str
    weekly_searches: list[int] = Field(min_length=72)
    reviews_last_30_days: int = Field(ge=0)
    top3_share: float = Field(ge=0, le=1)
    newcomers_in_top20: int = Field(ge=0, le=20)
    typical_price: float = Field(gt=0)
    profit_per_sale: float
    competing_listings: int = Field(ge=0)
    possible_versions: int = Field(ge=0)
    note: str
    reviews: list[Review]


class Market(Strict):
    kind: Literal["products", "themes"]
    sample: bool
    first_week: str
    last_week: str
    items: list[Item] = Field(min_length=1)


class Result(Strict):
    id: str
    name: str
    kind: Literal["products", "themes"]
    weeks_on_sale: int = Field(ge=0)
    sold: int = Field(ge=0)
    points: dict[str, int] | None = None  # copied from Scout's prediction, so it can learn from the result
    predicted: int | None = None


class Creator(Strict):
    sample: bool
    can_make: list[str]
    history: list[Result]


# AI replies
class Next(Strict):
    open: list[str]
    reason: str


class Complaint(Strict):
    review_id: str
    quote: str


class Assessment(Strict):
    id: str
    complaints: list[Complaint]
    angle: str
    automation: Literal["high", "partial", "low"]
    support: Literal["low", "high"]
    risk: Literal["none", "brand", "advice", "other"]
    why: str


class Assessments(Strict):
    items: list[Assessment]


class Doubt(Strict):
    id: str
    doubt: str
    severity: Literal["minor", "serious", "fatal"]


class Doubts(Strict):
    items: list[Doubt]


class Brief(Strict):
    working_title: str
    audience: str
    promise: str
    must_have: list[str]
    avoid: list[str]


class Picks(Strict):
    """Used only by the comparison test."""
    ids: list[str]
