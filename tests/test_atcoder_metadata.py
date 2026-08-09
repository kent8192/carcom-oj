import importlib.util
import pathlib
import unittest


SCRIPT = pathlib.Path(__file__).parents[1] / "scripts" / "atcoder-metadata.py"
SPEC = importlib.util.spec_from_file_location("atcoder_metadata", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
atcoder_metadata = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(atcoder_metadata)


class FakeResponse:
    def __init__(self, *, json_data=None, text=""):
        self._json_data = json_data
        self.text = text
        self.encoding = None

    def raise_for_status(self):
        pass

    def json(self):
        return self._json_data


class FakeSession:
    def __init__(self, responses):
        self.responses = responses
        self.requested = []

    def get(self, url, timeout):
        self.requested.append(url)
        return self.responses[url]


class AtCoderProblemsContestTest(unittest.TestCase):
    def test_virtual_contest_uses_ordered_numeric_aliases(self):
        contest_id = "8e93415c-11d8-4207-87f9-d987cec38b3d"
        contest_url = f"https://kenkoooo.com/atcoder/#/contest/show/{contest_id}"
        first_url = "https://atcoder.jp/contests/abc001/tasks/abc001_a"
        second_url = "https://atcoder.jp/contests/abc002/tasks/abc002_b"
        session = FakeSession(
            {
                f"https://kenkoooo.com/atcoder/internal-api/contest/get/{contest_id}": FakeResponse(
                    json_data={
                        "info": {"id": contest_id, "title": "practice"},
                        "problems": [
                            {"id": "abc002_b", "point": None, "order": 1},
                            {"id": "abc001_a", "point": None, "order": 0},
                        ],
                    }
                ),
                "https://kenkoooo.com/atcoder/resources/problems.json": FakeResponse(
                    json_data=[
                        {
                            "id": "abc001_a",
                            "contest_id": "abc001",
                            "problem_index": "A",
                            "name": "First Problem",
                            "title": "A. First Problem",
                        },
                        {
                            "id": "abc002_b",
                            "contest_id": "abc002",
                            "problem_index": "B",
                            "name": "Second Problem",
                            "title": "B. Second Problem",
                        },
                    ]
                ),
                first_url: FakeResponse(
                    text='<span class="h2">A - First Problem</span><p>Time Limit: 2 sec / Memory Limit: 64 MiB</p>'
                ),
                second_url: FakeResponse(
                    text='<span class="h2">B - Second Problem</span><p>Time Limit: 1.5 sec / Memory Limit: 1024 MiB</p>'
                ),
            }
        )

        result = atcoder_metadata.virtual_contest_from_url(session, contest_url)

        self.assertEqual(
            result,
            {
                "contest": contest_id,
                "package": f"contest{contest_id}",
                "site": "atcoder",
                "url": contest_url,
                "problems": [
                    {
                        "alias": "0",
                        "alphabet": "A",
                        "name": "First Problem",
                        "url": first_url,
                        "timeLimit": 2000,
                        "memoryLimit": 1024,
                    },
                    {
                        "alias": "1",
                        "alphabet": "B",
                        "name": "Second Problem",
                        "url": second_url,
                        "timeLimit": 2000,
                        "memoryLimit": 1024,
                    },
                ],
            },
        )
        self.assertEqual(
            session.requested,
            [
                f"https://kenkoooo.com/atcoder/internal-api/contest/get/{contest_id}",
                "https://kenkoooo.com/atcoder/resources/problems.json",
            ],
        )

    def test_virtual_contest_rejects_unknown_problem(self):
        contest_id = "unknown-problem"
        contest_url = f"https://kenkoooo.com/atcoder/#/contest/show/{contest_id}"
        session = FakeSession(
            {
                f"https://kenkoooo.com/atcoder/internal-api/contest/get/{contest_id}": FakeResponse(
                    json_data={
                        "info": {"id": contest_id, "title": "broken"},
                        "problems": [
                            {"id": "missing_a", "point": None, "order": 0}
                        ],
                    }
                ),
                "https://kenkoooo.com/atcoder/resources/problems.json": FakeResponse(
                    json_data=[]
                ),
            }
        )

        with self.assertRaisesRegex(
            ValueError,
            "problem not found in AtCoder Problems catalog: missing_a",
        ):
            atcoder_metadata.virtual_contest_from_url(session, contest_url)


if __name__ == "__main__":
    unittest.main()
