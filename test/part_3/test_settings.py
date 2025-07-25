# pyright: reportCallIssue=false
from unittest.mock import patch
from pydantic import ValidationError

import pytest
from settings import Settings
import os


def _valid_settings():
    return {
        "CLIENT_ID": "client-id",
        "CLIENT_SECRET": "client-secret",
        "KAFKA_USERNAME": "kafka-username",
        "KAFKA_PASSWORD": "kafka-password",
        "KAFKA_BOOTSTRAP_SERVER": "kafka:9092",
        "KAFKA_SECURITY_PROTOCOL": "SASL_SSL",
    }


@pytest.fixture(autouse=True)
def setup_environment_variables():
    with patch.dict(os.environ, _valid_settings()):
        yield


def test_settings_are_parsed():
    """
    Pydantic has an additional Python package called `pydantic-settings`:
    https://docs.pydantic.dev/latest/concepts/pydantic_settings/

    It enables us to add the same rich validation benefits to our environment
    variables.

    In this case, it's reading all the settings from the environment variables
    defined in the `setup_environment_variables` fixture into its model.
    """
    settings = Settings()

    assert settings.kafka_username == "kafka-username"
    assert settings.kafka_password == "kafka-password"
    assert settings.kafka_bootstrap_server == "kafka:9092"
    assert settings.kafka_security_protocol == "SASL_SSL"
    assert settings.client_id == "client-id"
    assert settings.client_secret == "client-secret"


def test_invidividual_settings_can_be_overwritten_in_constructor_for_testing():
    """
    When we're writing tests, we may want to overwrite some variables into the
    settings.

    The Settings model lets us overwrite any value using the object constructor.
    """

    settings = Settings(
        kafka_username="an-overwritten-username",
        kafka_password="an-overwritten-password",
    )

    assert settings.kafka_username == "an-overwritten-username"
    assert settings.kafka_password == "an-overwritten-password"

    # other settings are still parsed normally
    assert settings.client_id == "client-id"
    assert settings.client_secret == "client-secret"


def test_security_protocol_is_optional_and_defaults_to_sasl_ssl():
    """
    We can still apply the same kind of field constraints, default values, etc.
    as for standard Pydantic models.

    In here for example we can use the `Field` default value property.
    """
    environment_variables = _valid_settings()
    del environment_variables["KAFKA_SECURITY_PROTOCOL"]

    with patch.dict(os.environ, environment_variables, clear=True):
        settings = Settings()

        assert settings.kafka_security_protocol == "SASL_SSL"


@pytest.mark.parametrize("valid_protocol", ["PLAINTEXT", "SASL_SSL"])
def test_security_protocol_accepts_both_sasl_ssl_and_plaintext(valid_protocol):
    """
    We can still apply the same kind of field constraints, default values, etc.
    as for standard Pydantic models.
    """
    environment_variables = _valid_settings()
    environment_variables["KAFKA_SECURITY_PROTOCOL"] = valid_protocol

    with patch.dict(os.environ, environment_variables, clear=True):
        settings = Settings()

        assert settings.kafka_security_protocol == valid_protocol


def test_security_protocol_refuses_other_values():
    """
    We can still apply the same kind of field constraints, default values, etc.
    as for standard Pydantic models.

    In here for example we can use the `Literal` type to enforce a specific set
    of accepted values.
    """
    environment_variables = _valid_settings()
    environment_variables["KAFKA_SECURITY_PROTOCOL"] = (
        "an-unrecognized-security-protocol"
    )

    with patch.dict(os.environ, environment_variables, clear=True):

        with pytest.raises(ValidationError):
            Settings()


def test_settings_can_be_read_from_dot_env_file():
    """
    For local development, Pydantic can also read configuration from .env files:
    https://docs.pydantic.dev/latest/concepts/pydantic_settings/#dotenv-env-support

    Environment variables will still take priority over .env values. A .env
    file that doesn't exist will be ignored by Pydantic.
    """
    with patch.dict(os.environ, {}, clear=True):
        settings = Settings()

        assert settings.client_id == "client-id-from-dot-env"


def test_settings_can_read_from_multiple_env_files():
    """
    For local development, Pydantic can also read configuration from .env files :
    https://docs.pydantic.dev/latest/concepts/pydantic_settings/#dotenv-env-support

    You can provide a list of .env files. This might be especially useful if we have
    secrets we don't want to commit, but still want to commit non-secret values into
    a .env file.
    """
    with patch.dict(os.environ, {}, clear=True):
        settings = Settings()

        assert settings.client_id == "client-id-from-dot-env"
        assert settings.client_secret == "client-secret-from-dot-env-secret"
