from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class FlightSearchRequest(BaseModel):

    origin: str = Field(min_length=3, max_length=3)
    destination: str = Field(min_length=3, max_length=3)

    departure_date: date
    return_date: date | None = None

    adults: int = Field(default=1, ge=1, le=9)

    cabin_class: Literal[
        "economy",
        "premium_economy",
        "business",
        "first"
    ] = "economy"

    max_connections: int = Field(default=1, ge=0, le=5)

    @model_validator(mode="after")
    def validate_search(self):

        self.origin = self.origin.upper()
        self.destination = self.destination.upper()

        if self.origin == self.destination:
            raise ValueError(
                "Origin and destination cannot be the same"
            )

        if self.departure_date < date.today():
            raise ValueError(
                "Departure date cannot be in the past"
            )

        if (
            self.return_date is not None
            and self.return_date <= self.departure_date
        ):
            raise ValueError(
                "Return date must be after departure date"
            )

        return self
