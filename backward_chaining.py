from dataclasses import dataclass
from itertools import count


@dataclass(frozen=True)
class Predicate:
    """Represents a logical statement such as parent(alice, bob)."""

    name: str
    arguments: tuple[str, ...]

    def __str__(self) -> str:
        return f"{self.name}({', '.join(self.arguments)})"


@dataclass(frozen=True)
class Rule:
    """Represents conditions that lead to one conclusion."""

    conditions: tuple[Predicate, ...]
    conclusion: Predicate

    def __str__(self) -> str:
        conditions_text = " AND ".join(
            str(condition) for condition in self.conditions
        )
        return f"{conditions_text} -> {self.conclusion}"


def is_variable(term: str) -> bool:
    """Variables begin with an uppercase letter, such as X, Y, or Person."""

    return bool(term) and term[0].isupper()

def resolve_term(term: str, substitutions: dict[str, str]) -> str:
    """
    Follows variable assignments until it reaches a final value.

    Example:
    X -> Y
    Y -> alice

    Resolving X returns alice.
    """

    visited = set()

    while (
        is_variable(term)
        and term in substitutions
        and term not in visited
    ):
        visited.add(term)
        term = substitutions[term]

    return term


def unify_terms(
    left: str,
    right: str,
    substitutions: dict[str, str] | None = None,
) -> dict[str, str] | None:
    """
    Tries to make two individual terms match.

    Returns variable assignments when they can match.
    Returns None when they cannot match.
    """

    result = {} if substitutions is None else dict(substitutions)

    left = resolve_term(left, result)
    right = resolve_term(right, result)

    if left == right:
        return result

    if is_variable(left):
        result[left] = right
        return result

    if is_variable(right):
        result[right] = left
        return result

    return None


def unify_predicates(
    left: Predicate,
    right: Predicate,
    substitutions: dict[str, str] | None = None,
) -> dict[str, str] | None:
    """
    Tries to match two complete predicates.

    Example:
    parent(X, bob)
    parent(alice, bob)

    Result:
    {"X": "alice"}
    """

    if left.name != right.name:
        return None

    if len(left.arguments) != len(right.arguments):
        return None

    result = {} if substitutions is None else dict(substitutions)

    for left_argument, right_argument in zip(
        left.arguments,
        right.arguments,
    ):
        result = unify_terms(
            left_argument,
            right_argument,
            result,
        )

        if result is None:
            return None

    return result


def substitute_predicate(
    predicate: Predicate,
    substitutions: dict[str, str],
) -> Predicate:
    """
    Replaces variables in a predicate with their assigned values.
    """

    new_arguments = tuple(
        resolve_term(argument, substitutions)
        for argument in predicate.arguments
    )

    return Predicate(predicate.name, new_arguments)

_rule_use_counter = count()


def freshen_rule(rule: Rule) -> Rule:
    """
    Gives a rule fresh variable names each time it is used.

    Example:
    parent(X, Y) -> ancestor(X, Y)

    might temporarily become:
    parent(X_0, Y_0) -> ancestor(X_0, Y_0)
    """

    use_number = next(_rule_use_counter)
    replacements: dict[str, str] = {}

    def fresh_term(term: str) -> str:
        if not is_variable(term):
            return term

        if term not in replacements:
            replacements[term] = f"{term}_{use_number}"

        return replacements[term]

    fresh_conditions = tuple(
        Predicate(
            condition.name,
            tuple(fresh_term(argument) for argument in condition.arguments),
        )
        for condition in rule.conditions
    )

    fresh_conclusion = Predicate(
        rule.conclusion.name,
        tuple(
            fresh_term(argument)
            for argument in rule.conclusion.arguments
        ),
    )

    return Rule(fresh_conditions, fresh_conclusion)


def prove_conditions(
    conditions: tuple[Predicate, ...],
    facts: tuple[Predicate, ...],
    rules: tuple[Rule, ...],
    substitutions: dict[str, str],
    visited: set[str],
) -> list[dict[str, str]]:
    """
    Attempts to prove every condition in a rule.

    All conditions must succeed for the rule to succeed.
    """

    if not conditions:
        return [substitutions]

    first_condition = conditions[0]
    remaining_conditions = conditions[1:]

    first_solutions = backward_chain(
        first_condition,
        facts,
        rules,
        substitutions,
        visited,
    )

    all_solutions: list[dict[str, str]] = []

    for solution in first_solutions:
        remaining_solutions = prove_conditions(
            remaining_conditions,
            facts,
            rules,
            solution,
            visited,
        )

        all_solutions.extend(remaining_solutions)

    return all_solutions


def backward_chain(
    goal: Predicate,
    facts: tuple[Predicate, ...],
    rules: tuple[Rule, ...],
    substitutions: dict[str, str] | None = None,
    visited: set[str] | None = None,
) -> list[dict[str, str]]:
    """
    Works backward from a goal and searches for ways to prove it.
    """

    current_substitutions = (
        {}
        if substitutions is None
        else dict(substitutions)
    )

    active_goals = set() if visited is None else set(visited)

    current_goal = substitute_predicate(
        goal,
        current_substitutions,
    )

    goal_key = str(current_goal)

    if goal_key in active_goals:
        return []

    active_goals.add(goal_key)

    solutions: list[dict[str, str]] = []

    # First, check whether the goal directly matches a fact.
    for fact in facts:
        match = unify_predicates(
            current_goal,
            fact,
            current_substitutions,
        )

        if match is not None:
            solutions.append(match)

    # If needed, try rules whose conclusions match the goal.
    for rule in rules:
        fresh_rule = freshen_rule(rule)

        match = unify_predicates(
            fresh_rule.conclusion,
            current_goal,
            current_substitutions,
        )

        if match is None:
            continue

        rule_solutions = prove_conditions(
            fresh_rule.conditions,
            facts,
            rules,
            match,
            active_goals,
        )

        solutions.extend(rule_solutions)

    return solutions


def ask(
    goal: Predicate,
    facts: tuple[Predicate, ...],
    rules: tuple[Rule, ...],
) -> bool | list[dict[str, str]]:
    """
    Provides a readable answer to a query.

    Ground queries return True or False.
    Variable queries return possible variable values.
    """

    solutions = backward_chain(goal, facts, rules)

    query_variables = [
        argument
        for argument in goal.arguments
        if is_variable(argument)
    ]

    if not query_variables:
        return bool(solutions)

    answers: list[dict[str, str]] = []
    seen_answers: set[tuple[tuple[str, str], ...]] = set()

    for solution in solutions:
        answer = {
            variable: resolve_term(variable, solution)
            for variable in query_variables
        }

        answer_key = tuple(sorted(answer.items()))

        if answer_key not in seen_answers:
            seen_answers.add(answer_key)
            answers.append(answer)

    return answers