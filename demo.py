from backward_chaining import Predicate, Rule, ask


facts = (
    Predicate("parent", ("alice", "bob")),
    Predicate("parent", ("bob", "carol")),
    Predicate("parent", ("alice", "diana")),
    Predicate("parent", ("diana", "eric")),
)


rules = (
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


queries = (
    Predicate("parent", ("alice", "bob")),
    Predicate("grandparent", ("alice", "carol")),
    Predicate("grandparent", ("bob", "eric")),
    Predicate("grandparent", ("alice", "Who")),
)


print("BACKWARD CHAINING DEMO")
print("=" * 40)

print("\nKnown facts:")
for fact in facts:
    print(" -", fact)

print("\nRules:")
for rule in rules:
    print(" -", rule)

print("\nQueries:")

for query in queries:
    result = ask(query, facts, rules)

    print()
    print("Query:", query)
    print("Result:", result)