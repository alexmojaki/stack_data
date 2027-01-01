import os.path
import re

from stack_data import FrameInfo, Options, BlankLines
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


def test_blank_lines_single_are_not_line_gaps():
    from .samples.formatter_example import blank_lines

    try:
        blank_lines()
    except IndexError:
        result = Serializer(
            options=Options(blank_lines=BlankLines.SINGLE)
        ).format_exception()

    frames = [
        frame
        for part in result
        for frame in part["frames"]
        if frame["type"] == "frame"
        and frame["filename"].endswith("formatter_example.py")
    ]
    lines = frames[-1]["lines"]
    blank_ranges = [
        (line["begin_lineno"], line["end_lineno"])
        for line in lines
        if line["type"] == "blank_lines"
    ]
    assert blank_ranges == [(81, 81), (83, 84)]
    assert {"type": "line_gap"} not in lines
