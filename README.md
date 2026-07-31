# Week 7: Backward Chaining Logical Inference

## Overview

This project implements a simple backward-chaining inference engine in Python. The program uses a knowledge base containing facts and logical rules and attempts to determine whether a query can be proven.

The goal of this project was to understand logical inference more deeply by implementing the reasoning process directly rather than relying on an existing symbolic reasoning system such as Prolog.

The engine supports:

- Facts
- Rules with one or more conditions
- Variables
- Unification
- Variable substitution
- Backward chaining
- Recursive reasoning
- Variable queries
- Multiple possible answers
- Basic cycle prevention

---

## Forward Chaining vs. Backward Chaining

Forward chaining and backward chaining are two different ways of performing logical inference.

### Forward Chaining

Forward chaining begins with the facts that are already known and repeatedly applies rules to discover new facts.

For example:

```text
Facts:
parent(alice, bob)
parent(bob, carol)

Rule:
parent(X, Y) AND parent(Y, Z)
-> grandparent(X, Z)
```

A forward-chaining system would begin with the two parent facts and apply the rule to derive:

```text
grandparent(alice, carol)
```

Forward chaining therefore moves from:

```text
known facts -> new conclusions
```

### Backward Chaining

Backward chaining starts with a specific query and works backward to determine what would need to be true for the query to succeed.

For example, suppose the query is:

```text
grandparent(alice, carol)
```

The program finds the rule:

```text
parent(X, Y) AND parent(Y, Z)
-> grandparent(X, Z)
```

It determines that:

```text
X = alice
Z = carol
```

The problem is then reduced to proving:

```text
parent(alice, Y)
parent(Y, carol)
```

The knowledge base contains:

```text
parent(alice, bob)
parent(bob, carol)
```

Therefore:

```text
Y = bob
```

and the original query is proven true.

Backward chaining therefore moves from:

```text
desired conclusion -> required conditions -> known facts
```

---

## Predicates

The program represents logical statements using predicates.

For example:

```text
parent(alice, bob)
```

contains:

- Predicate name: `parent`
- First argument: `alice`
- Second argument: `bob`

In Python, this is represented as:

```python
Predicate("parent", ("alice", "bob"))
```

---

## Variables

Variables represent values that are not yet known.

This project treats words beginning with uppercase letters as variables.

For example:

```text
parent(X, Y)
```

contains the variables `X` and `Y`.

A statement such as:

```text
parent(alice, bob)
```

contains fixed values rather than variables.

During reasoning, the program may determine:

```text
X = alice
Y = bob
```

---

## Rules

Rules describe how new conclusions can be proven.

For example:

```text
parent(X, Y) AND parent(Y, Z)
-> grandparent(X, Z)
```

The conditions are:

```text
parent(X, Y)
parent(Y, Z)
```

The conclusion is:

```text
grandparent(X, Z)
```

All of the conditions must be proven before the conclusion can be considered true.

---

## Unification

Unification is the process of determining whether two logical expressions can match by assigning values to variables.

For example:

```text
parent(X, bob)

parent(alice, bob)
```

can be unified using:

```text
X = alice
```

However:

```text
parent(X, carol)

parent(alice, bob)
```

cannot be unified because `carol` and `bob` are different fixed values.

Unification allows general rules containing variables to be applied to specific facts.

---

## How Backward Chaining Works

The backward-chaining algorithm follows these general steps:

1. Begin with a query, also called a goal.
2. Check whether the goal directly matches a known fact.
3. If not, search for rules whose conclusions match the goal.
4. Use unification to determine the necessary variable assignments.
5. Treat the conditions of the matching rule as new goals.
6. Recursively attempt to prove each new goal.
7. If every required condition can be proven, the original query succeeds.
8. If no fact or rule can prove the query, it fails.

For example:

```text
Goal:
ancestor(alice, frank)
```

The system may reduce this to:

```text
parent(alice, bob)
ancestor(bob, frank)
```

Then:

```text
parent(bob, carol)
ancestor(carol, frank)
```

Finally:

```text
parent(carol, frank)
```

Because this final statement is a known fact, the previous goals can also be proven.

---

## Recursive Reasoning

The ancestor rule demonstrates recursion:

```text
parent(X, Y) AND ancestor(Y, Z)
-> ancestor(X, Z)
```

The definition of `ancestor` contains another `ancestor` condition.

This allows the program to reason across an arbitrary number of generations rather than only one or two levels.

For example:

```text
alice -> bob -> carol -> frank
```

allows the system to prove:

```text
ancestor(alice, frank)
```

even though that statement was never directly stored as a fact.

---

## Cycle Prevention

Recursive rules can sometimes cause a reasoning system to repeatedly investigate the same goal.

The program keeps track of goals that are already being explored in the current reasoning path.

If the same goal appears again, that path is stopped.

This prevents simple logical cycles from causing infinite recursion.

---

## Project Files

```text
week7-logical-inference/
|
|-- backward_chaining.py
|-- demo.py
|-- test_backward_chaining.py
|-- README.md
```

### backward_chaining.py

Contains the main inference engine, including:

- Predicate representation
- Rule representation
- Variable detection
- Unification
- Substitution
- Recursive backward chaining
- Cycle prevention
- Query handling

### demo.py

Creates a small family knowledge base and demonstrates several queries.

### test_backward_chaining.py

Contains automated tests that check the reasoning engine across different situations.

### README.md

Explains the logical concepts, implementation, and instructions for running the project.

---

## Running the Demo

From the project folder, run:

```bash
python demo.py
```

The demo tests queries such as:

```text
parent(alice, bob)
grandparent(alice, carol)
grandparent(bob, eric)
grandparent(alice, Who)
```

Example output:

```text
Query: parent(alice, bob)
Result: True

Query: grandparent(alice, carol)
Result: True

Query: grandparent(bob, eric)
Result: False

Query: grandparent(alice, Who)
Result: [{'Who': 'carol'}, {'Who': 'eric'}]
```

---

## Running the Tests

Run:

```bash
python -m unittest test_backward_chaining.py -v
```

The test suite checks:

1. Direct facts
2. Missing facts
3. Rule-based inference
4. False rule-based queries
5. Recursive inference
6. Variable queries
7. Multiple recursive answers
8. Unprovable recursive queries

If every test succeeds, Python reports:

```text
OK
```

---

## What I Learned

This project helped demonstrate the difference between storing knowledge and reasoning with knowledge.

A fact represents information that is already known, while a rule describes how additional conclusions can be reached. Backward chaining does not calculate every possible conclusion in advance. Instead, it starts from a specific query and searches only for information that could help prove that query.

Implementing unification also showed how variables allow general logical rules to work with many different facts. Recursive rules make it possible to reason through chains of relationships, while cycle prevention is needed to prevent recursive reasoning from continuing indefinitely.

Implementing the inference process directly in Python made the individual steps of symbolic reasoning more visible than using a reasoning system such as Prolog, where much of the inference process is handled internally.