from typing import Literal
from pydantic import BaseModel, Field


class Vehicle(BaseModel):
    make: str | None = Field(description="e.g. Mazda. null if not mentioned")
    model: str | None = Field(description="e.g. CX-5. null if not mentioned")
    year: str | None = Field(description="e.g. 2019. null if not mentioned")
    rego: str | None = Field(description="Registration plate. null if not given. Never guess.")


class Damage(BaseModel):
    area: str = Field(description="e.g. rear bumper, front left wheel")
    type: str = Field(description="e.g. dent, scratch, crack, kerb rash")
    severity: Literal["minor", "moderate", "major", "unknown"] = Field(
        description="Judge from photos if provided. 'unknown' if there are no photos showing it."
    )

class JobCard(BaseModel):
    summary: str = Field(description="One plain-English sentence for the front desk")
    vehicle: Vehicle
    damage: list[Damage]
    service_line: Literal["panel_repair", "wheel_repair", "both", "unclear"]
    urgency: Literal["low", "normal", "high"]
    missing_info: list[str] = Field(description="What staff still need before they can quote")
    customer_reply: str = Field(description="Short, friendly reply. Never quote a price or a date.")

JobStatus = Literal["new", "awaiting_info", "quoted", "booked", "in_progress", "completed"]


class Job(BaseModel):
    id: int
    created_at: str
    status: JobStatus
    customer_name: str
    customer_email: str
    customer_phone: str
    card: JobCard