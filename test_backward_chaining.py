import unittest

from backward_chaining import Predicate, Rule, ask


class TestBackwardChaining(unittest.TestCase):

    def setUp(self):
        self.facts = (
            Predicate("parent", ("alice", "bob")),
            Predicate("parent", ("bob", "carol")),
            Predicate("parent", ("alice", "diana")),
            Predicate("parent", ("diana", "eric")),
            Predicate("parent", ("carol", "frank")),
        )

        self.rules = (
            Rule(
                conditions=(
                    Predicate("parent", ("X", "Y")),
                ),
                conclusion=Predicate(
                    "ancestor",
                    ("X", "Y"),
                ),
            ),

            Rule(
                conditions=(
                    Predicate("parent", ("X", "Y")),
                    Predicate("ancestor", ("Y", "Z")),
                ),
                conclusion=Predicate(
                    "ancestor",
                    ("X", "Z"),
                ),
            ),

            Rule(
                conditions=(
                    Predicate("parent", ("X", "Y")),
                    Predicate("parent", ("Y", "Z")),
                ),
                conclusion=Predicate(
                    "grandparent",
                    ("X", "Z"),
                ),
            ),
        )

    def test_direct_fact(self):
        query = Predicate("parent", ("alice", "bob"))

        self.assertTrue(
            ask(query, self.facts, self.rules)
        )

    def test_missing_fact(self):
        query = Predicate("parent", ("carol", "alice"))

        self.assertFalse(
            ask(query, self.facts, self.rules)
        )

    def test_rule_based_inference(self):
        query = Predicate(
            "grandparent",
            ("alice", "carol"),
        )

        self.assertTrue(
            ask(query, self.facts, self.rules)
        )

    def test_false_rule_based_query(self):
        query = Predicate(
            "grandparent",
            ("bob", "eric"),
        )

        self.assertFalse(
            ask(query, self.facts, self.rules)
        )

    def test_recursive_inference(self):
        query = Predicate(
            "ancestor",
            ("alice", "frank"),
        )

        self.assertTrue(
            ask(query, self.facts, self.rules)
        )

    def test_variable_query(self):
        query = Predicate(
            "grandparent",
            ("alice", "Who"),
        )

        result = ask(
            query,
            self.facts,
            self.rules,
        )

        self.assertEqual(
            result,
            [
                {"Who": "carol"},
                {"Who": "eric"},
            ],
        )

    def test_multiple_recursive_answers(self):
        query = Predicate(
            "ancestor",
            ("alice", "Who"),
        )

        result = ask(
            query,
            self.facts,
            self.rules,
        )

        people = {
            answer["Who"]
            for answer in result
        }

        self.assertEqual(
            people,
            {
                "bob",
                "carol",
                "diana",
                "eric",
                "frank",
            },
        )

    def test_unprovable_recursive_query(self):
        query = Predicate(
            "ancestor",
            ("eric", "alice"),
        )

        self.assertFalse(
            ask(query, self.facts, self.rules)
        )


if __name__ == "__main__":
    unittest.main()