from typing import Annotated, Optional, TypeVar

import pydash
from pydantic import BeforeValidator, PlainSerializer


def _extract_single_value(value: list):
    return pydash.get(value, "[0].data")


def _inject_single_value(value):
    return [{"data": value}]


def _extract_multiple_values(value: Optional[list[dict]]):
    if value is None:
        return value
    return [value_dict["data"] for value_dict in value]


def _inject_multiple_values(value: Optional[list]):
    if value is None:
        return value

    return [{"data": x} for x in value]


SingleValueExtractor = BeforeValidator(_extract_single_value)
SingleValueInjector = PlainSerializer(_inject_single_value)

MultipleValuesExtractor = BeforeValidator(_extract_multiple_values)
MultipleValuesInjector = PlainSerializer(_inject_multiple_values)

T = TypeVar("T")
SingleNestedValue = Annotated[T, SingleValueExtractor, SingleValueInjector]
MultipleNestedValues = Annotated[T, MultipleValuesExtractor, MultipleValuesInjector]
