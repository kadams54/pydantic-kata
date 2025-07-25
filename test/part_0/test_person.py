from pydantic import ValidationError
import pytest
from person import Person


def test_model_can_initialize_attributes_from_constructor():
    """
    Pydantic automatically generates a constructor for the model that accepts
    all attributes as keyword arguments.
    """
    Person(first_name="John", last_name="Smith")


def test_model_can_be_validated_from_arbitrary_input():
    """
    `model_validate` accepts any raw input and raises a validation error when
    the input can't be successfully validated.

    Validation is Pydantic's version of parsing or deserialization and they
    named it that way because it does more than transform data from one format
    to another, but also run validation logic. More context :
    https://docs.pydantic.dev/latest/concepts/models/#tldr

    In a lot of examples online you'll see that they use the class constructor
    while unpacking the keyword arguments instead (`Person(**input)`).

    That works, but only with dictionaries and can be problematic when you're
    looking to validate other types of inputs like lists or strings.

    I also believe it might be causing issues with static typing because we'd
    need to ensure the input data is properly typed to match the constructor
    arguments, which we want Pydantic to do for us at runtime instead.

    Throughout the official documentation, Pydantic always uses factory methods
    like `model_validate`.
    """
    model = Person.model_validate({"first_name": "John", "last_name": "Smith"})

    assert model.first_name == "John"
    assert model.last_name == "Smith"


def test_model_can_be_validated_from_json():
    """
    Pydantic offers a way to run validation straight from JSON text.

    This is quicker than running `json.loads` ourselves, then passing the
    result to `model_validate`. See reference :
    https://docs.pydantic.dev/latest/concepts/performance/#use-model_validate_json-not-model_validatejsonloads
    """
    model = Person.model_validate_json('{"first_name": "John", "last_name": "Smith"}')

    assert model.first_name == "John"
    assert model.last_name == "Smith"


def test_model_can_be_dumped_to_native_python_structures():
    """
    `model_dump` will serialize the model to a standard python `dict`
    """
    model = Person(first_name="John", last_name="Smith")

    assert model.model_dump() == {"first_name": "John", "last_name": "Smith"}


def test_model_can_be_dumped_to_json():
    """
    `model_dump_json` will directly serialize the data to JSON text
    """
    model = Person(first_name="John", last_name="Smith")

    assert model.model_dump_json() == '{"first_name":"John","last_name":"Smith"}'


def test_model_can_generate_associated_json_schema():
    """
    Pydantic is equipped to generate JSON Schema definitions compatible with
    Swagger that matches its out-of-the-box validation logic.

    That would mean a single schema for us to maintain instead of writing the
    JSON Schema definition, then writing code to implement it.
    """
    expected_json_schema = {
        "properties": {
            "first_name": {"title": "First Name", "type": "string"},
            "last_name": {"title": "Last Name", "type": "string"},
        },
        "required": ["first_name", "last_name"],
        "title": "Person",
        "type": "object",
    }

    assert Person.model_json_schema() == expected_json_schema


@pytest.mark.parametrize(
    "invalid_input", [{"first_name": "John"}, {"last_name": "Smith"}, {}]
)
def test_model_ensures_required_attributes_present(invalid_input):
    """
    By default, all attributes are required.
    """
    with pytest.raises(ValidationError):
        Person.model_validate(invalid_input)


@pytest.mark.parametrize(
    "invalid_input",
    [
        {"first_name": "John", "last_name": None},
        {"first_name": None, "last_name": "Smith"},
    ],
)
def test_model_refuses_attributes_of_invalid_types(invalid_input):
    """
    By default, the attribute types will be validated.
    """
    with pytest.raises(ValidationError):
        Person.model_validate(invalid_input)
