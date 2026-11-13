"""An issue file is never seen half-written: readers don't take the issue
lock, so a write must replace the file in one step."""

import threading

from mcp import issues


def test_write_replaces_whole_file_and_leaves_no_temp(tmp_path):
    target = tmp_path / "7.md"
    target.write_text("---\nid: 7\n---\nold\n")
    issues._write_atomic(target, "---\nid: 7\n---\nnew\n")
    assert target.read_text() == "---\nid: 7\n---\nnew\n"
    assert not [p for p in tmp_path.iterdir() if p.name.endswith(".tmp")]


def test_reader_never_sees_an_empty_file(tmp_path):
    target = tmp_path / "7.md"
    body = "---\nid: 7\n---\n" + "x" * 200_000
    target.write_text(body)
    stop = threading.Event()
    seen_empty = []

    def read():
        while not stop.is_set():
            if not target.read_text().startswith("---"):
                seen_empty.append(True)

    reader = threading.Thread(target=read)
    reader.start()
    for _ in range(300):
        issues._write_atomic(target, body)
    stop.set()
    reader.join()
    assert not seen_empty
