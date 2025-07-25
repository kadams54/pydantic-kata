from nested_models import NestedModel


def _nested_entity_input_without_identifiers():
    return {
        "content": {
            "identifiers": [],
            "status": [
                {
                    "data": "Active",
                }
            ],
        },
    }


def _nested_entity_input_with_identifiers():
    return {
        "content": {
            "identifiers": [
                {
                    "data": {
                        "type": [{"data": "HR ID"}],
                        "id": [{"data": "1234"}],
                    },
                }
            ],
            "status": [
                {
                    "data": "Active",
                }
            ],
        },
    }


def test_nested_entity_status_can_easily_be_modified_in_validated_state():
    """
    This test is meant as a showcase of how we could use custom validators
    and generics to tame upfront more complex data structures.

    In this example, we would only have to design a few validators and serializers
    to make our models easier to maintain and modify.

    This is made even easier because annotations can be made for generic types:
    https://docs.pydantic.dev/latest/concepts/types/#generics
    """

    input = _nested_entity_input_without_identifiers()
    parsed_model = NestedModel.model_validate(input)
    parsed_model.content.status = "Inactive"

    serialized_model = parsed_model.model_dump()

    assert serialized_model["content"]["status"][0]["data"] == "Inactive"


def test_nested_entity_identifier_can_easily_be_modified():
    """
    To make this pass, we need to update the `NestedModel.Content.Identifier`
    class to use our custom type annotations for `SingleNestedValue`.

    That would enable Pydantic to handle under the hood the list of
    value-dictionaries without our own code having to deal with it.
    """

    input = _nested_entity_input_with_identifiers()
    parsed_model: NestedModel = NestedModel.model_validate(input)
    parsed_model.content.identifiers[0].id = "9876"
    parsed_model.content.identifiers[0].type = "Inactive"

    serialized_model = parsed_model.model_dump()

    assert (
        serialized_model["content"]["identifiers"][0]["data"]["id"][0]["data"] == "9876"
    )
    assert (
        serialized_model["content"]["identifiers"][0]["data"]["type"][0]["data"]
        == "Inactive"
    )
