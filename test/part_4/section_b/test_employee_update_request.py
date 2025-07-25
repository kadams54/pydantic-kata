from typing import Optional
from pydantic import ValidationError
import pytest

from employee_update_request import EmployeeRequest


def _employee_hired_payload() -> dict[str, Optional[str]]:
    return {
        "employment_status": "hired",
        "employee_number": "123456",
        "first_name": "John",
        "last_name": "Smith",
        "start_date": "2023-05-23",
    }


def _employee_terminated_payload() -> dict[str, Optional[str]]:
    return {
        "employment_status": "terminated",
        "employee_number": "123456",
        "termination_date": "2023-12-07",
    }


def test_employee_hired_validates_from_sample_payload():
    """
    The EmployeeUpdateRequest class is trying to model both the hired and
    terminated updates without being either.

    The hired update has the following required fields:

    - `employment_status`
    - `employee_number`
    - `first_name`
    - `last_name`
    - `start_date`

    The terminated update has the following required fields:

    - `employment_status`
    - `employee_number`
    - `termination_date`

    Because most fields are required on one of the two but not the other, most
    fields are marked as optional.

    This puts us in the awkward situation where only sending `employee_number` and
    `employment_status` would be accepted by Pydantic, but wouldn't satisfy our
    business needs for any request.

    The solution?

    We can define both the hired and terminated requests in two different
    Pydantic models, then use a discriminated union. That way, we can lean on
    Pydantic to instantiate the right model depending on the input.

    Create two models with the right fields:
    - `EmployeeHiredRequest`
    - `EmployeeTerminatedRequest`

    Both of these models should have a single possible literal value in their
    `employment_status` field.

    Both of these models should have no `Optional` attributes and no default
    values.

    Then, we can define a Pydantic discriminated union:
    https://docs.pydantic.dev/latest/concepts/unions/#discriminated-unions

    It's going to be a little complex because we also need to specify the
    `discriminator` attribute with a `Field` call, but luckily we can add
    it right on the type itself with `Annotated`:

    ```
    EmployeeHiredOrTerminatedRequest = Annotated[
        Union[EmployeeHiredRequest, EmployeeTerminatedRequest],
        Field(discriminator='employment_status'),
    ]
    ```

    Now, this is a `Union` type. There's no way for us to run Pydantic
    validation on this since it's not a Pydantic Model right? Luckily we can
    use a `TypeAdapter` to run Pydantic validation on that specific type:

    ```
    EmployeeRequest = TypeAdapter(EmployeeHiredOrTerminatedRequest)
    ```

    With this, when using the `EmployeeRequest` to validate incoming data,
    Pydantic will first look at `employment_status` to determine which model
    to use, then run that model's validation and return an instance of the
    matching model.

    We're still accepting the same kinds of requests as before, but now our
    models are much more representative of the possible scenarios compared to
    the previous "accept everything as optional" model.

    For instance, a hired update without a `start_date` would be rejected and
    likewise a terminated update without a `termination_date` would also be
    rejected.
    """

    payload = _employee_hired_payload()

    EmployeeRequest.validate_python(payload)


def test_employee_terminated_validates_from_sample_payload():
    payload = _employee_terminated_payload()

    EmployeeRequest.validate_python(payload)


def test_only_sending_employment_status_and_employee_number_is_invalid():
    payload = {"employment_status": "hired", "employee_number": "123456"}

    with pytest.raises(ValidationError):
        EmployeeRequest.validate_python(payload)


@pytest.mark.parametrize("required_field", list(_employee_hired_payload()))
def test_employee_hired_fields_are_all_required(required_field: str):
    payload = _employee_hired_payload()
    del payload[required_field]

    with pytest.raises(ValidationError):
        EmployeeRequest.validate_python(payload)


@pytest.mark.parametrize("required_field", list(_employee_hired_payload()))
def test_employee_hired_fields_cannot_be_none(required_field: str):
    payload = _employee_hired_payload()
    payload[required_field] = None

    with pytest.raises(ValidationError):
        EmployeeRequest.validate_python(payload)


@pytest.mark.parametrize("required_field", list(_employee_terminated_payload()))
def test_employee_terminated_fields_are_all_required(required_field: str):
    payload = _employee_terminated_payload()
    del payload[required_field]

    with pytest.raises(ValidationError):
        EmployeeRequest.validate_python(payload)


@pytest.mark.parametrize("required_field", list(_employee_terminated_payload()))
def test_employee_terminated_fields_cannot_be_none(required_field: str):
    payload = _employee_terminated_payload()
    payload[required_field] = None

    with pytest.raises(ValidationError):
        EmployeeRequest.validate_python(payload)


def test_employee_hired_is_parsed_to_dedicated_type():
    # import is here so the missing class doesn't crash the whole test file
    from employee_update_request import EmployeeHiredRequest

    payload = _employee_hired_payload()

    parsed_request = EmployeeRequest.validate_python(payload)

    assert isinstance(parsed_request, EmployeeHiredRequest)


def test_employee_terminated_is_parsed_to_dedicated_type():
    # import is here so the missing class doesn't crash the whole test file
    from employee_update_request import EmployeeTerminatedRequest

    payload = _employee_terminated_payload()

    parsed_request = EmployeeRequest.validate_python(payload)

    assert isinstance(parsed_request, EmployeeTerminatedRequest)


def test_employee_request_json_schema_represents_the_dual_nature_of_the_model():
    expected_schema = {
        "$defs": {
            "EmployeeHiredRequest": {
                "properties": {
                    "employment_status": {
                        "const": "hired",
                        "title": "Employment Status",
                    },
                    "employee_number": {"title": "Employee Number", "type": "string"},
                    "first_name": {"title": "First Name", "type": "string"},
                    "last_name": {"title": "Last Name", "type": "string"},
                    "start_date": {
                        "format": "date",
                        "title": "Start Date",
                        "type": "string",
                    },
                },
                "required": [
                    "employment_status",
                    "employee_number",
                    "first_name",
                    "last_name",
                    "start_date",
                ],
                "title": "EmployeeHiredRequest",
                "type": "object",
            },
            "EmployeeTerminatedRequest": {
                "properties": {
                    "employment_status": {
                        "const": "terminated",
                        "title": "Employment Status",
                    },
                    "employee_number": {"title": "Employee Number", "type": "string"},
                    "termination_date": {
                        "format": "date",
                        "title": "Termination Date",
                        "type": "string",
                    },
                },
                "required": [
                    "employment_status",
                    "employee_number",
                    "termination_date",
                ],
                "title": "EmployeeTerminatedRequest",
                "type": "object",
            },
        },
        "discriminator": {
            "mapping": {
                "hired": "#/$defs/EmployeeHiredRequest",
                "terminated": "#/$defs/EmployeeTerminatedRequest",
            },
            "propertyName": "employment_status",
        },
        "oneOf": [
            {"$ref": "#/$defs/EmployeeHiredRequest"},
            {"$ref": "#/$defs/EmployeeTerminatedRequest"},
        ],
    }

    assert EmployeeRequest.json_schema() == expected_schema
