from pydantic import BaseModel


class SampleRequest(BaseModel):
    id: str
    employee_number: str
    name: str
    type: str
    years_worked: int
    start_date: str
    phones: list
