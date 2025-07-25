from pydantic import BaseModel


class SnakeCasedModel(BaseModel):
    first_name: str
    last_name: str
    employee_number: str
