from pydantic import ValidationError
import pytest
from address_list import AddressList, Address


def _valid_address():
    return {"street_number": 123, "street": "Hope Rd", "postal_code": "12345-6789"}


def test_address_list_validates_to_address_object():
    """
    What happens when we want to run Pydantic-like validation on
    non-Pydantic models?

    Pydantic offers a `TypeAdapter` for that :
    https://docs.pydantic.dev/latest/concepts/type_adapter/

    It's created by passing in a python type and offers the same kind of
    Pydantic benefits as having models :

    - `validate_json`
    - `validate_python`
    - `dump_python`
    - `dump_json`
    - `json_schema`

    Of course, for dict-like objects it's still way simpler to use a standard
    model.

    But for non-dict objects like `list` (potentially lists of Pydantic models)
    or direct values like `Optional[UUID]` it can be really helpful.

    Of course, if the type is annotated with Pydantic constraints through
    `Field`, a `BeforeValidator` or a `PlainSerializer` for example,
    a TypeAdater should recognize these and run them for you.
    """
    input = [_valid_address()]

    result = AddressList.validate_python(input)

    assert isinstance(result[0], Address)


def test_address_list_can_be_parsed_from_json():
    input = '[{"street_number": 123, "street": "Hope Rd", "postal_code": "12345-6789"}]'

    result = AddressList.validate_json(input)

    assert isinstance(result[0], Address)


def test_address_list_validates_address_inputs():
    input = [{"street_number": None, "street": None, "postal_code": None}]

    with pytest.raises(ValidationError):
        AddressList.validate_python(input)


def test_address_list_can_be_dumped_to_python_objects():
    input = [_valid_address()]

    result = AddressList.validate_python(input)

    assert input == AddressList.dump_python(result)


def test_address_list_can_be_dumped_to_json_bytes():
    input = [_valid_address()]

    result = AddressList.validate_python(input)
    assert (
        AddressList.dump_json(result)
        == b'[{"street_number":123,"street":"Hope Rd","postal_code":"12345-6789"}]'
    )


def test_address_list_can_generate_json_schema():
    json_schema = {
        "$defs": {
            "Address": {
                "properties": {
                    "street_number": {"title": "Street Number", "type": "integer"},
                    "street": {"title": "Street", "type": "string"},
                    "postal_code": {"title": "Postal Code", "type": "string"},
                },
                "required": ["street_number", "street", "postal_code"],
                "title": "Address",
                "type": "object",
            }
        },
        "items": {"$ref": "#/$defs/Address"},
        "type": "array",
    }

    assert AddressList.json_schema() == json_schema
