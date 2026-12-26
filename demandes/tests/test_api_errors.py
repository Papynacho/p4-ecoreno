from demandes.api_errors import custom_exception_handler


def test_handler_does_not_translate_value_error():
    result = custom_exception_handler(ValueError("bug"), {})
    assert result is None
