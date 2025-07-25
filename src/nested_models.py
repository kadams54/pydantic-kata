from pydantic import BaseModel
from nested_values_adapters import SingleNestedValue, MultipleNestedValues


class Identifier(BaseModel):
    # TODO use the SingleNestedValue here so
    # pydantic knows how to handle the nested data
    type: str
    id: str


class Content(BaseModel):
    identifiers: MultipleNestedValues[list[Identifier]]
    status: SingleNestedValue[str]


class NestedModel(BaseModel):
    content: Content
