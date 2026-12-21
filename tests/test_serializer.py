import os.path
import re

from stack_data import FrameInfo
from stack_data.serializing import Serializer
from tests.utils import compare_to_file_json


class MyFormatter(Serializer):
    def should_include_frame(self, frame_info: FrameInfo) -> bool:
        return frame_info.filename.endswith(("formatter_example.py", "<string>", "cython_example.pyx"))

    def format_variable_value(self, value) -> str:
        result = super().format_variable_value(value)
        result = re.sub(r'0x\w+', '0xABC', result)
        return result

    def format_frame(self, frame) -> dict:
        result = super().format_frame(frame)
        result["filename"] = os.path.basename(result["filename"])
        return result


def test_example():
    from .samples.formatter_example import bar, format_frame, format_stack1

    result = dict(
        format_frame=(format_frame(MyFormatter())),
        format_stack=format_stack1(MyFormatter(show_variables=True)),
    )

    try:
        bar()
    except Exception:
        result.update(
            plain=MyFormatter(show_variables=True).format_exception(),
            pygmented=MyFormatter(show_variables=True, pygmented=True).format_exception(),
            pygmented_html=MyFormatter(show_variables=True, pygmented=True, html=True).format_exception(),
        )


    compare_to_file_json(result, "serialize", pygmented=True)


def test_html_escaping():
    def frame_with_payload():
        payload = "<i>&</i>"
        raise ValueError(payload)

    try:
        frame_with_payload()
    except ValueError as e:
        escaped = Serializer(html=True, show_variables=True).format_exception(e)
        plain = Serializer(show_variables=True).format_exception(e)

    assert escaped[-1]["exception"]["message"] == "&lt;i&gt;&amp;&lt;/i&gt;"
    assert plain[-1]["exception"]["message"] == "<i>&</i>"

    # the qualname of the inner function contains "<locals>"
    names = [frame["name"] for frame in escaped[-1]["frames"] if frame["type"] == "frame"]
    assert any("&lt;locals&gt;" in name for name in names)
    assert not any("<" in name for name in names)
