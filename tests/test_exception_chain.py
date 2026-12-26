import traceback

from stack_data import Formatter
from stack_data.serializing import Serializer


def test_self_cause():
    error = ValueError("self cause")
    try:
        raise error from error
    except ValueError:
        lines = list(Formatter().format_exception())
        parts = Serializer().format_exception()

    assert lines.count("ValueError: self cause\n") == 1
    assert traceback._cause_message not in lines
    assert len(parts) == 1
    assert parts[0]["tail"] == ""


def test_cycle_through_context():
    try:
        try:
            raise ValueError("initial")
        except ValueError as initial:
            try:
                raise TypeError("wrapper")
            except TypeError as wrapper:
                initial.__cause__ = wrapper
            raise
    except ValueError as error:
        lines = list(Formatter().format_exception(error))
        parts = Serializer().format_exception(error)

    assert lines.count("TypeError: wrapper\n") == 1
    assert lines.count("ValueError: initial\n") == 1
    assert lines.count(traceback._cause_message) == 1
    assert traceback._context_message not in lines
    assert [part["exception"]["message"] for part in parts] == ["wrapper", "initial"]
    assert [part["tail"] for part in parts] == [traceback._cause_message.strip(), ""]
