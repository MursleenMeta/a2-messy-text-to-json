
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class Extracted(BaseModel):

    model_config = ConfigDict(extra="forbid")

    job_title: Optional[str] = None

    company: Optional[str] = None

    location: Optional[str] = None

    salary: Optional[str] = None

    experience: Optional[str] = None

    skills: list[str] = Field(default_factory=list)

    employment_type: Optional[str] = None

    work_mode: Optional[str] = None
