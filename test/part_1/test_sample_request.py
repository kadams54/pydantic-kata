from datetime import datetime, timezone, timedelta
from uuid import UUID
from pydantic import ValidationError
import pytest
from sample_request import SampleRequest
from test.fake_data import valid_home_phone, valid_request


def test_id_should_only_accept_uuids():
    """
    Pydantic supports a large number of out-of-the-box Python types:
    https://docs.pydantic.dev/latest/api/standard_library_types/

    More specifically in this case, it also supports the UUID type:
    https://docs.pydantic.dev/latest/api/standard_library_types/#uuid
    """
    request = valid_request()

    request["id"] = "not-an-uuid"

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_id_should_be_of_type_uuid():
    request = valid_request()

    parsed_model = SampleRequest.model_validate(request)

    assert isinstance(
        parsed_model.id,
        UUID,
    )


def test_id_is_optional():
    """
    Marking an attribute as optional is done by adding a default value with
    `Field`:
    https://docs.pydantic.dev/latest/concepts/fields/
    """
    request = valid_request()
    del request["id"]

    SampleRequest.model_validate(request)


def test_id_defaults_to_a_new_uuid():
    """
    A default value doesn't have to always be `None`. For a date, it could be
    `datetime.now` for example. For an UUID, it could just be a new UUID.

    That way we know for a fact that the `id` field will never be `None`, even
    if it's not present in the validated payload.

    In this case, you can use `uuid.uuid4()` to generate a new default UUID.
    """
    request = valid_request()
    del request["id"]

    parsed_model = SampleRequest.model_validate(request)

    assert isinstance(parsed_model.id, UUID)


def test_id_defaults_to_a_new_uuid_every_time():
    """
    By default, Pydantic will always make a copy of the default value before
    assigning it to a new model.

    That's really helpful when the default value is an empty list (`[]`) or an
    empty dict (`{}`).

    This is less helpful for default values that have meaningful state like a
    UUID or `datetime.now`.

    Here's the documentation for handling default values with dynamic values:
    https://docs.pydantic.dev/latest/concepts/models/#fields-with-dynamic-default-values
    """
    request = valid_request()
    del request["id"]

    parsed_model_one = SampleRequest.model_validate(request)
    parsed_model_two = SampleRequest.model_validate(request)

    assert parsed_model_one.id != parsed_model_two.id


@pytest.mark.parametrize(
    "invalid_length_employee_number",
    [
        "12345",
        "1234567",
    ],
)
def test_employee_number_has_to_be_length_6(invalid_length_employee_number):
    """
    The Pydantic `Field` function allows us to set constraints on the data. Most
    of them target numbers and strings.

    Here's the documentation for string constraints:
    https://docs.pydantic.dev/latest/concepts/fields/#string-constraints
    """

    request = valid_request()

    request["employee_number"] = invalid_length_employee_number

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


@pytest.mark.parametrize(
    "employee_number",
    [
        "123z56",
        "123Z56",
        "12.,56",
    ],
)
def test_employee_number_can_only_contain_digits(employee_number):
    """
    There are two easy ways for us to do this:

    First, we can use a regular expression (regex) to ensure all the characters
    are digits.

    Pydantic supports this out-of-the-box with the `pattern` string constraint.
    Here's a regex that ensures that from start (`^`) to end(`$`), there are
    only digits (`[0-9]+`): `^[0-9]+$`

    Second, we could be running Python code to enhance the Pydantic validation
    using `Annotated` validators:
    https://docs.pydantic.dev/latest/concepts/validators/

    This is a bit more involved, but is much more versatile because it enables
    custom validation logic when the out-of-the-box logic isn't enough.  It also
    comes with the drawback of not providing accompanying JsonSchema-compatible
    annotations in the OpenAPI docs.
    """

    request = valid_request()

    request["employee_number"] = employee_number

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_employee_number_strips_whitespaces():
    """
    The easiest way of doing this would be to write our own `Annotated`
    validator: https://docs.pydantic.dev/latest/concepts/validators/

    Remember, there are multiple types of validators:
    https://docs.pydantic.dev/latest/concepts/validators/#before-after-wrap-and-plain-validators

    - `BeforeValidator` runs before Pydantic validation
    - `AfterValidator` runs after Pydantic validation
    - `PlainValidator` replaces Pydantic validation
    - `WrapValidator` should be ignored until you really have a specific
    need.
    """

    request = valid_request()
    request["employee_number"] = " " + request["employee_number"] + " "

    parsed_model = SampleRequest.model_validate(request)

    assert parsed_model.employee_number == "123456"


def test_name_being_pii_is_hidden_when_serialized():
    """
    Pydantic also comes with a lot of their own custom types:
    https://docs.pydantic.dev/latest/api/types/

    These interact in various ways with validation/serialization.

    In this case, Pydantic provides a `SecretStr` type:
    https://docs.pydantic.dev/latest/api/types/#pydantic.types.SecretStr

    It's not a panacea because it will also block serialization of the value
    without custom serialization, but it's pretty helpful when receiving
    sensitive data that we don't want to expose by error.
    """

    request = valid_request()
    request["name"] = "Mickey Mouse"

    parsed_model = SampleRequest.model_validate(request)
    parsed_model_json = parsed_model.model_dump_json()

    assert "Mickey Mouse" not in parsed_model_json


def test_name_being_pii_is_hidden_when_transformed_to_str():
    """
    Pydantic also comes with a lot of their own custom types:
    https://docs.pydantic.dev/latest/api/types/

    These interact in various ways with validation/serialization.

    In this case, Pydantic provides a `SecretStr` type:
    https://docs.pydantic.dev/latest/api/types/#pydantic.types.SecretStr

    It's not a panacea because it will also block serialization of the value
    without custom serialization, but it's pretty helpful when receiving
    sensitive data that we don't want to expose by error.
    """

    request = valid_request()
    request["name"] = "Mickey Mouse"

    parsed_model = SampleRequest.model_validate(request)
    stringified_model = str(parsed_model)

    assert "Mickey Mouse" not in stringified_model


def test_name_being_pii_is_hidden_when_transformed_using_repr():
    """
    Pydantic also comes with a lot of their own custom types:
    https://docs.pydantic.dev/latest/api/types/

    These interact in various ways with validation/serialization.

    In this case, Pydantic provides a `SecretStr` type:
    https://docs.pydantic.dev/latest/api/types/#pydantic.types.SecretStr

    It's not a panacea because it will also block serialization of the value
    without custom serialization, but it's pretty helpful when receiving
    sensitive data that we don't want to expose by error.
    """

    request = valid_request()
    request["name"] = "Mickey Mouse"

    parsed_model = SampleRequest.model_validate(request)
    stringified_model = repr(parsed_model)

    assert "Mickey Mouse" not in stringified_model


@pytest.mark.parametrize("type", ["part-time", "full-time"])
def test_type_accepts_part_time_and_full_time(type):
    """
    Pydantic has really good support for the Python out-of-the-box `Literal`
    type:
    https://docs.pydantic.dev/latest/api/standard_library_types/#typingliteral

    Here's the Python standard library definition of `Literal`:
    https://docs.python.org/3/library/typing.html#typing.Literal

    `Literal` is a way for us to define exact sets of valid values. This makes
    them much more specific than broad types like `str` or `int`. It also
    enables pretty neat tab-completion features with IDEs when the types are
    correctly propagated.
    """

    request = valid_request()
    request["type"] = type

    SampleRequest.model_validate(request)


@pytest.mark.parametrize(
    "invalid_type",
    ["partTime", "Full-Time", "anything-else", None],
)
def test_type_cannot_be_other_values(invalid_type):
    """
    Pydantic has really good support for the Python out-of-the-box `Literal`
    type:
    https://docs.pydantic.dev/latest/api/standard_library_types/#typingliteral

    Here's the Python standard library definition of `Literal`:
    https://docs.python.org/3/library/typing.html#typing.Literal

    `Literal` is a way for us to define exact sets of valid values. This makes
    them much more specific than broad types like `str` or `int`. It also
    enables pretty neat tab-completion features with IDEs when the types are
    correctly propagated.
    """

    request = valid_request()
    request["type"] = invalid_type

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_years_worked_coerces_text():
    """
    By default, Pydantic will try to coerce input values into the desired type.

    Here it showcases `str` to `int`, but there's much more where that came from
    and Pydantic has a rather large supported conversion table:
    https://docs.pydantic.dev/latest/concepts/conversion_table/

    If needed, type coercion can be turned off by using the `strict=True` on the
    model, field, or type level.
    """
    request = valid_request()
    request["years_worked"] = "12"

    parsed_model = SampleRequest.model_validate(request)

    assert parsed_model.years_worked == 12


def test_years_worked_cannot_be_negative():
    """
    The Pydantic `Field` function allows us to set constraints on the data. Most
    of them target numbers and strings.

    Here's the documentation for numerical constraints:
    https://docs.pydantic.dev/latest/concepts/fields/#numeric-constraints
    """
    request = valid_request()
    request["years_worked"] = -1

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_years_worked_cannot_be_bigger_than_50():
    """
    The Pydantic `Field` function allows us to set constraints on the data. Most
    of them target numbers and strings.

    Here's the documentation for numerical constraints:
    https://docs.pydantic.dev/latest/concepts/fields/#numeric-constraints
    """
    request = valid_request()
    request["years_worked"] = 51

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


@pytest.mark.parametrize("valid_value", [0, 15, 50])
def test_years_worked_is_valid_within_range(valid_value):
    request = valid_request()
    request["years_worked"] = valid_value

    SampleRequest.model_validate(request)


def test_start_date_defaults_to_none():
    """
    Marking an attribute as optional is done by adding a default value with
    `Field`:
    https://docs.pydantic.dev/latest/concepts/fields/
    """
    request = valid_request()
    del request["start_date"]

    parsed_model = SampleRequest.model_validate(request)

    assert parsed_model.start_date is None


def test_start_date_can_be_explicitly_none():
    """
    Marking a type as being either <something> or `None` is done using the
    `typing.Optional` type.

    Here's the official documentation on that:
    https://docs.python.org/3/library/typing.html#typing.Optional

    You might have been able to set a default value of `None` because Pydantic
    doesn't validate default values unless you explicitly activate it.

    In order to pass in a `None` value to this field though, `None` has to be
    defined as a valid value via the `Optional` type hint.
    """
    request = valid_request()
    request["start_date"] = None

    parsed_model = SampleRequest.model_validate(request)

    assert parsed_model.start_date is None


def test_start_date_is_coerced_to_datetime():
    """
    A datetime string still has to be parsed in order to access the contained
    data.

    Like for UUIDs, Pydantic will do most of the work for you if you mark the
    field as `datetime`

    Even if the `start_date` input is a datetime string, Pydantic will attempt
    to coerce that value for you!

    Here's the link to the larger pydantic conversion table:
    https://docs.pydantic.dev/latest/concepts/conversion_table/
    """
    request = valid_request()

    parsed_model = SampleRequest.model_validate(request)

    assert isinstance(parsed_model.start_date, datetime)


def test_start_date_cannot_convert_an_invalid_datetime_string():
    """
    If type conversion fails, Pydantic will still raise a ValidationError.
    """
    request = valid_request()
    request["start_date"] = "not a date"

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_start_date_cannot_be_in_the_future():
    """
    Pydantic also comes with a lot of their own custom types:
    https://docs.pydantic.dev/latest/api/types/

    These interact in various ways with validation/serialization.

    In this case, Pydantic provides a `PastDatetime` type:
    https://docs.pydantic.dev/latest/api/types/#pydantic.types.PastDatetime
    """

    request = valid_request()
    request["start_date"] = datetime.now(timezone.utc) + timedelta(days=1)

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_start_date_serializes_to_a_timestamp():
    """
    Pydantic supports writing custom serialization logic:
    https://docs.pydantic.dev/latest/concepts/serialization/#custom-serializers

    You can use a decorated function on the model for custom serialization, but
    the easiest way, in my opinion, of doing that is to use the functional
    serializers like `PlainSerializer`:
    https://docs.pydantic.dev/latest/api/functional_serializers/#pydantic.functional_serializers

    You could define a new one by passing in a lambda like: `lambda x:
    x.timestamp()`.

    With custom serialization logic handled directly by the library, it'll
    simplify a lot of our response generation code. Additionally, we'll only
    ever need to write it once and we'll be able to use it everywhere.
    """

    request = valid_request()

    parsed_model = SampleRequest.model_validate(request)
    serialized_model = parsed_model.model_dump()

    expected_timestamp = 1646164206.0
    assert serialized_model["start_date"] == expected_timestamp


def test_phones_cannot_be_null():
    """
    This means that the type hint on `phones` cannot be `Optional`. Otherwise,
    `None` would be an acceptable value.
    """
    request = valid_request()
    request["phones"] = None

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)


def test_phones_defaults_to_empty_list():
    """
    Marking an attribute as optional is done by adding a default value with
    `Field`:
    https://docs.pydantic.dev/latest/concepts/fields/

    Pydantic will copy the provided default value every time it's used in a new model.
    That means you will get a different empty list in different models and
    shouldn't be scared of the same list being shared across different models.
    """
    request = valid_request()
    del request["phones"]

    parsed_model = SampleRequest.model_validate(request)

    assert parsed_model.phones == []


def test_phones_can_only_have_work_home_types():
    """
    In order to validate nested data like sub-dictionaries or contents of a
    list, Pydantic supports using nested models:
    https://docs.pydantic.dev/latest/concepts/models/#nested-models

    In this case, for example, you would define a `Phone` Pydantic model and
    update the `list` annotation to specify that it contains these models
    (`list[Phone]`).

    That way, Pydantic will know that the contents of the list are supposed to
    be a `Phone` and will run any and all phone-related validations.

    The `Phone` model should have two fields:

    - `number`: a string
    - `type`: more on `type`'s, er, type below

    For this specific validation we want the `type` property to be marked
    as a `typing.Literal` that only accepts `home` and `work`:
    https://docs.python.org/3/library/typing.html#typing.Literal
    """
    request = valid_request()
    request["phones"] = [
        valid_home_phone() | {"type": "coffee-shop"},
    ]

    with pytest.raises(ValidationError):
        SampleRequest.model_validate(request)
