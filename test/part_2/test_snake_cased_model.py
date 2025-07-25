from snake_cased_model import SnakeCasedModel


def test_snake_cased_request_maps_properly():
    """
    Pydantic can use aliases for its attributes when validating/serializing:
    https://docs.pydantic.dev/latest/concepts/alias/

    This helps isolate our code from the outside reality and conventions.

    You could define these aliases by hand in the `Field` function.

    Pydantic also offers to configure your models to automatically generate
    missing aliases using special functions called alias generators:
    https://docs.pydantic.dev/latest/concepts/alias/#using-alias-generators

    Pydantic comes with generators for common naming conventions like
    snake_case, camelCase and PascalCase.

    In this case, we'd use `to_pascal`. Automatic alias generation can save us a
    lot of time with larger models.
    """

    input_data = {
        "FirstName": "John",
        "LastName": "Smith",
        "EmployeeNumber": "123456",
    }

    validated_model = SnakeCasedModel.model_validate(input_data)

    assert validated_model.first_name == "John"
    assert validated_model.last_name == "Smith"
    assert validated_model.employee_number == "123456"


def test_snake_cased_request_serializes_using_the_attribute_names_by_default():
    input_data = {
        "FirstName": "John",
        "LastName": "Smith",
        "EmployeeNumber": "123456",
    }

    validated_model = SnakeCasedModel.model_validate(input_data)
    serialized_model = validated_model.model_dump()

    expected_snake_cased_dict = {
        "first_name": "John",
        "last_name": "Smith",
        "employee_number": "123456",
    }
    assert serialized_model == expected_snake_cased_dict


def test_snake_cased_request_can_serialize_back_into_pascal_case():
    input_data = {
        "FirstName": "John",
        "LastName": "Smith",
        "EmployeeNumber": "123456",
    }

    validated_model = SnakeCasedModel.model_validate(input_data)
    serialized_model = validated_model.model_dump(
        by_alias=True,  # This is what's making pydantic use the aliases for serialization
    )

    assert serialized_model == input_data
