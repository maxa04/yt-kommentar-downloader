import csv
import importlib.util
from pathlib import Path

import httplib2
from googleapiclient.errors import HttpError

spec = importlib.util.spec_from_file_location(
    "kd", Path(__file__).parent.parent / "Youtube-Kommentar-Downloader.py")
kd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kd)

ID = "rXUPwNKth4w"


class Request:
    def __init__(self, response):
        self.response = response

    def execute(self):
        return self.response


class Resource:
    def __init__(self, pages):
        self.pages, self.calls = pages, []

    def list(self, **kwargs):
        self.calls.append(kwargs)
        return Request(self.pages[kwargs.get("pageToken")])


def snippet(author, text):
    return {"snippet": {"authorDisplayName": author, "textDisplay": text}}


def thread(author, total, inline=()):
    top = {"id": author, **snippet(author, "hallo")}
    return {"snippet": {"topLevelComment": top, "totalReplyCount": total},
            "replies": {"comments": list(inline)}}


class YouTube:
    def __init__(self, threads, replies=None):
        self.t, self.r = Resource(threads), Resource(replies or {})

    def commentThreads(self):
        return self.t

    def comments(self):
        return self.r


def test_extract_video_id():
    for text in (ID, f" {ID} ", f"https://www.youtube.com/watch?v={ID}&t=5",
                 f"youtu.be/{ID}?si=x", f"https://m.youtube.com/shorts/{ID}",
                 f"https://www.youtube.com/live/{ID}"):
        assert kd.extract_video_id(text) == ID, text
    for text in ("", "abc", f"https://evil.example/watch?v={ID}", "http://[", "youtube.com/watch"):
        assert kd.extract_video_id(text) is None, text


def test_pagination_of_threads_and_replies():
    yt = YouTube(
        {None: {"items": [thread("a", 2)], "nextPageToken": "p2"},
         "p2": {"items": [thread("b", 1, [snippet("c", "x")])]}},
        {None: {"items": [snippet("r1", "1")], "nextPageToken": "n"},
         "n": {"items": [snippet("r2", "2")]}})
    counts = []
    threads = kd.get_comment_threads(yt, ID, counts.append)
    assert [[r["Autor"] for r in t["Antworten"]] for t in threads] == [["r1", "r2"], ["c"]]
    assert counts == [3, 5]
    assert len(yt.r.calls) == 2  # nur für den unvollständigen Thread


def test_writers(tmp_path):
    threads = [{"Autor": "@a", "Kommentar": "=1+1", "Antworten": [{"Autor": "b", "Kommentar": "x\ny"}]}]
    kd.write_txt(tmp_path / "o", threads)
    assert (tmp_path / "o").read_text(encoding="utf-8") == "@a: =1+1\n\tb (Antwort): x\n\t    y\n\n"
    kd.write_csv(tmp_path / "c", threads)
    with open(tmp_path / "c", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[1:] == [["'@a", "'=1+1", ""], ["b", "x\ny", "'@a"]]


def test_error_never_shows_key():
    error = HttpError(httplib2.Response({"status": 400}), b"oops",
                      uri="https://x/?key=SECRET")
    assert "SECRET" not in kd.describe_error(error, "SECRET")
    assert "SECRET" not in kd.describe_error(OSError("GET ?key=SECRET"), "SECRET")
    body = b'{"error":{"message":"m","errors":[{"reason":"commentsDisabled"}]}}'
    error = HttpError(httplib2.Response({"status": 403, "content-type": "application/json"}), body)
    assert "deaktiviert" in kd.describe_error(error, "SECRET")


def test_safe_filename():
    assert kd.safe_filename("../a/b: c?") == "ab c"
    assert kd.safe_filename("???") == "youtube_comments"
    assert len(kd.safe_filename("ü" * 500).encode()) <= 200
