"""The form that the agent fills in. Version 1.0"""

from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Line(BaseModel):
    text: str = Field(description="What was bought, in English, at most five words")
    amount: float = Field(description="Total amount of this line, without VAT")


class Invoice(BaseModel):
    document: Literal["invoice", "reminder", "other"]
    supplier: str = Field(description="Name of the company that wants the money")
    number: str | None = Field(description="Invoice number. null if there is none")
    order: str | None = Field(description="Our order number, like PO-2041")
    issued: date | None
    due: date | None = Field(description="Last day to pay. null if not clear")
    currency: str = Field(description="Three letters, for example EUR")
    lines: list[Line]
    net: float
    vat: float
    total: float
    needs_human: bool = Field(description="true if a person must look at it")
    reason: str = Field(description="Why a person is needed, one short sentence")
