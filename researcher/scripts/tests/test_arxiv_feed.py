"""Offline arXiv discovery checks. The only accepted network destination is the API."""

import errno
import io
import json
import sys
import unittest
from contextlib import nullcontext
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    import arxiv_feed as feed
    import loop_discover as loop
    import loop_common
finally:
    sys.path.pop(0)


def atom(*ids):
    items = "".join(
        f"<entry><id>{identifier}</id><title> A\n title </title>"
        "<author><name>First</name></author><author><name>Other</name></author>"
        "<link href='https://other.invalid/secret'/></entry>" for identifier in ids
    )
    return f'<feed xmlns="http://www.w3.org/2005/Atom">{items}</feed>'.encode()


class ArxivTests(unittest.TestCase):
    def test_metadata_has_no_authority_to_select_a_fetch_target(self):
        record, = feed.parse_feed(atom("http://arxiv.org/abs/2404.06654v3"), "q")
        self.assertEqual(record["url"], "https://arxiv.org/abs/2404.06654v3")
        self.assertEqual(record["author_or_org"], "First et al.")
        self.assertEqual(record["title"], "A title")
        self.assertNotIn("other.invalid", str(record))
        self.assertEqual(feed.parse_feed(atom(), "q"), [])
        self.assertIsNone(feed.NoRedirects().redirect_request(None, None, 302, "", {}, "https://other.invalid"))

    def test_invalid_page_cannot_be_partial_success(self):
        for data in (b"", b"<feed/>", b"<!DOCTYPE feed>" + atom(), atom()[:-3],
                     b"x" * (feed.MAX_BYTES + 1), atom("https://arxiv.org/api/errors#bad"),
                     atom("https://arxiv.org/abs/2404.06654v2", "http://other.invalid/abs/2404.06654"),
                     atom("https://arxiv.org/abs/2404.06654v2?redirect=1")):
            with self.assertRaises(ValueError):
                feed.parse_feed(data, "q")

    def test_refused_queue_lock_cannot_admit_a_writer(self):
        with TemporaryDirectory() as tmp, patch.object(loop_common, "LOCK_DIR", Path(tmp)), \
                patch.object(loop_common.fcntl, "flock", side_effect=OSError(errno.EACCES, "lock denied")):
            with self.assertRaises(OSError), loop_common.queue_lock("inbox"):
                self.fail("entered without a lock")

    def test_one_request_and_cooldown_even_on_outage(self):
        with patch.object(feed, "queue_lock", return_value=nullcontext()), \
                patch.object(feed.time, "sleep") as sleep, patch.object(feed, "build_opener") as opener:
            response = io.BytesIO(atom("http://arxiv.org/abs/2404.06654v1"))
            response.status = 200
            request = opener.return_value.open
            request.return_value = response
            self.assertEqual(len(feed.search("ti:memory&x=y")), 1)
            self.assertIn("search_query=ti%3Amemory%26x%3Dy", request.call_args.args[0].full_url)
            self.assertEqual(request.call_args.kwargs["timeout"], 30)
            request.side_effect = TimeoutError("offline")
            with self.assertRaises(TimeoutError):
                feed.search("q")
            self.assertEqual(request.call_count, 2)
            self.assertEqual(sleep.call_count, 2)
            sleep.assert_called_with(3)

    def test_discovery_is_opt_in_bounded_and_idempotent(self):
        folder = Path(self.enterContext(TemporaryDirectory()))
        self.enterContext(patch.object(loop, "QUEUE_DIR", folder))
        self.enterContext(patch.object(loop, "queue_lock", return_value=nullcontext()))
        self.enterContext(patch.object(loop, "active_run_urls", return_value={"https://arxiv.org/abs/2404.06654"}))
        self.enterContext(patch.object(loop, "closed_run_urls", return_value=set()))
        search = self.enterContext(patch.object(feed, "search"))
        search.return_value = feed.parse_feed(atom("http://arxiv.org/abs/2404.06654v3",
            "http://arxiv.org/abs/2612.35738v1", "http://arxiv.org/abs/2612.35738v2"), "q")
        config = {"feeds": {"arxiv_query": "q"}, "budgets": {"max_inbox_size": 1}}
        loop.discover({}, False, 2)
        loop.discover(config, False, 0)
        search.assert_not_called()
        self.assertEqual(loop.discover(config, True, 3)["new"], 1)
        inbox = folder / "inbox.jsonl"
        self.assertFalse(inbox.exists())
        self.assertEqual(loop.discover(config, False, 3)["new"], 1)
        self.assertEqual(json.loads(inbox.read_text())["url"], "https://arxiv.org/abs/2612.35738v1")
        config["budgets"]["max_inbox_size"] = 5
        self.assertEqual(loop.discover(config, False, 3)["new"], 0)
        search.side_effect = TimeoutError("offline")
        config["feeds"]["manual_seed"] = "researcher/discovery/manual-seed.jsonl"
        result = loop.discover(config, False, 1)
        self.assertFalse(result["ok"])
        self.assertIn("offline", result["feed_error"])
        self.assertEqual(result["new"], 1)
