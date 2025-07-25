from pydantic import BaseModel


class Address(BaseModel):
    street_number: int
    street: str
    postal_code: str


# TODO use a `pydantic.TypeAdapter` instead
AddressList = list[Address]
