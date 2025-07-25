from pydantic import ValidationError
import pytest
from sample_request import SampleRequest
from test.fake_data import valid_home_phone, valid_request, valid_work_phone


@pytest.mark.parametrize(
    "valid_name",
    ["EMPLOYEE", "emp_no", "employee_number", "employeeNumber", "EmployeeNumber"],
)
def test_employee_number_can_be_parsed_from_multiple_names_and_serializes_to_employee_number(
    valid_name,
):
    """
    This page is an in-depth explanation of aliases in Pydantic:
    https://docs.pydantic.dev/latest/concepts/alias/

    Pydantic aliases typically only support a single string to keep
    serialization simple. However, input data isn't always as simple. Data
    might be contained in this field, or that field.

    In order to handle multiple potential incoming fields, Pydantic supports a
    `validation_alias` with complex types:
    https://docs.pydantic.dev/latest/concepts/alias/#aliaspath-and-aliaschoices

    For this case, we will use the `AliasChoice` option to specify multiple
    possible fields.
    """

    request = valid_request()
    del request["employee_number"]
    request[valid_name] = "123456"

    parsed_model = SampleRequest.model_validate(request)
    serialized_model = parsed_model.model_dump()

    assert parsed_model.employee_number == "123456"
    assert serialized_model["employee_number"] == "123456"


def test_employee_number_can_also_be_read_from_a_nested_structure():
    """
    This page is an in-depth explanation of aliases in Pydantic:
    https://docs.pydantic.dev/latest/concepts/alias/

    Pydantic aliases typically only support a single string to keep
    serialization simple.  However, input data isn't always as simple. Data
    might be contained in this field, or that field.

    In order to handle multiple potential incoming fields, Pydantic supports a
    `validation_alias` with complex types:
    https://docs.pydantic.dev/latest/concepts/alias/#aliaspath-and-aliaschoices

    For this case, we will add an additional alias choice: an `AliasPath` that
    helps navigate nested incoming structures.

    Unfortunately, there is no out-of-the-box equivalent for serializing to
    nested structures.
    """
    request = valid_request()
    del request["employee_number"]
    request["employees"] = [{"number": "123456"}]

    parsed_model = SampleRequest.model_validate(request)
    serialized_model = parsed_model.model_dump()

    assert parsed_model.employee_number == "123456"
    assert serialized_model["employee_number"] == "123456"


def test_employee_number_field_can_contain_a_contractor_number():
    """
    The contractor number validation is a string of length 7 consisting of the letters CON followed by digits.
    A valid example would be CON1234.
    You can use the regular expression pattern `^CON[0-9]+$` to validate the content.

    So far, we've mostly used `Field` constraints on a model attribute.

    In order to handle the `employee_number` field satisfying two different sets of
    constraints, we have to move these constraints away from the model attribute
    directly.

    We can define the `Field` constraints directly on a type annotation using
    `typing.Annotated`:

    Python:
    https://docs.python.org/3/library/typing.html#typing.Annotated

    Pydantic:
    https://docs.pydantic.dev/latest/concepts/fields/#using-annotated

    It will add metadata to the type that Pydantic will be able to detect and
    run validation on.

    For example, we could define the following types:

    ```python

    ContractorNumber = Annotated[str, Field(<your-constraints-here>)]

    EmployeeNumber = Annotated[str, Field(<your-constraints-here>)]

    ```

    Then, we can annotate the `employee_number` field directly with these types using a
    `typing.Union`:
    https://docs.python.org/3/library/typing.html#typing.Union

    Pydantic will automatically pickup on the union and will attempt to validate
    to the type that matches the constraints the best.

    For example, we could have `Union[ContractorNumber, EmployeeNumber]` now.

    Note: _type-specific_ constraints, like `min_length`, should be specified in
    the `Field` for the type (`EmployeeNumber`) but _attribute-specific_ settings, like
    `validation_alias`, should stay in a `Field` set for the attribute (`employee_number`).
    Pydantic will handle combining both the type `Field` and the attribute
    `Field` appropriately.
    """
    request = valid_request()
    request["employee_number"] = "CON1234"

    SampleRequest.model_validate(request)


@pytest.mark.parametrize(
    "invalid_contractor_number",
    [
        "ABC1234",
        "1234567",
        "CON123",
        "CON12345",
    ],
)
def test_employee_number_field_respects_contractor_number_validation(
    invalid_contractor_number,
):
    request = valid_request()
    request["employee_number"] = invalid_contractor_number

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_phones_work_phone_must_have_an_extension():
    """
    Now we're starting to introduce competing validation logic between work
    phones and home phones.

    The best way of doing that is by defining different Pydantidc models with
    their own validation logic.

    We can handle these differing Pydantic models using a discriminated union
    with `str` discriminators:
    https://docs.pydantic.dev/latest/concepts/unions/#discriminated-unions

    Make sure to add a `discriminator="type"` attribute to the `Field` for
    phones. That way, Pydantic will look at the `type` attribute on each phone
    input for what Model it should validate for. Otherwise it'll run validation
    for all possible models and keep the best matching one.

    For our example, we can define `WorkPhone` and `HomePhone` models.

    For this specific test, making a field required means making sure it does
    not have a default value. Notice that it's only the `WorkPhone` that should
    have this restriction. `HomePhone` might not even have an `extension`
    field.
    """
    request = valid_request()
    invalid_work_phone = valid_work_phone()
    del invalid_work_phone["extension"]
    request["phones"] = [invalid_work_phone]

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_phones_home_phone_number_being_pii_is_hidden_when_serialized():
    """
    We can use the `SecretStr` type from Pydantic here.
    """
    request = valid_request()
    home_phone = valid_home_phone()
    request["phones"] = [home_phone]

    parsed_model = SampleRequest.model_validate(request)
    parsed_model_json = parsed_model.model_dump_json()

    assert home_phone["number"] not in parsed_model_json


def test_phones_work_phone_number_is_not_hidden_when_serialized():
    """
    The `WorkPhone` number can just be a str here.

    This is a good way to double check that the discriminated
    union between the `WorkPhone` and the `HomePhone` is correctly setup.
    """
    request = valid_request()
    work_phone = valid_work_phone()
    request["phones"] = [work_phone]

    parsed_model = SampleRequest.model_validate(request)
    parsed_model_json = parsed_model.model_dump_json()

    assert work_phone["number"] in parsed_model_json
