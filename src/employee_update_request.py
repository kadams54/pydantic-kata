from datetime import date
from typing import Literal, Optional
from pydantic import BaseModel, Field, TypeAdapter


class EmployeeUpdateRequest(BaseModel):
    employment_status: Literal["hired", "terminated"]
    employee_number: str
    first_name: Optional[str] = Field(default=None)
    last_name: Optional[str] = Field(default=None)
    start_date: Optional[date] = Field(default=None)
    termination_date: Optional[date] = Field(default=None)


# Using a TypeAdapter here is a hint
# You'll need to keep using this to pass all the tests
EmployeeRequest = TypeAdapter(EmployeeUpdateRequest)
