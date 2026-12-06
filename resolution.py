def negate_literal(literal):
  """Returns the negation of a single literal."""
  return literal[1:] if literal.startswith("~") else "~" + literal


def resolve(ci, cj):
  """Applies the resolution rule to two clauses (sets of literals).

  Returns a list of all possible resolvent clauses.
  """
  resolvents = []
  for literal in ci:
    neg_lit = negate_literal(literal)
    if neg_lit in cj:
      # Combine clauses without the complementary pair
      new_clause = (ci - {literal}) | (cj - {neg_lit})
      resolvents.append(frozenset(new_clause))
  return resolvents


def pl_resolution(kb, query):
  """Proves whether KB entails query using resolution refutation.

  kb: list of sets representing CNF clauses query: string representing a single
  literal to prove
  """
  # 1. Add the negated query to the knowledge base
  clauses = set(frozenset(c) for c in kb)
  negated_query = frozenset({negate_literal(query)})
  clauses.add(negated_query)

  print(f"Initial Clauses (KB + ~Query): {[set(c) for c in clauses]}\n")

  new = set()
  while True:
    clause_list = list(clauses)
    n = len(clause_list)

    # 2. Pairwise resolution
    for i in range(n):
      for j in range(i + 1, n):
        resolvents = resolve(clause_list[i], clause_list[j])
        for res in resolvents:
          if len(res) == 0:
            print(
                f"Contradiction found! Resolved {set(clause_list[i])} and"
                f" {set(clause_list[j])} -> {{}}"
            )
            return True
          new.add(res)

    # 3. If no new clauses are generated, entailment fails
    if new.issubset(clauses):
      print("No new clauses can be derived. Entailment failed.")
      return False

    clauses |= new


# --- Example Usage (Wumpus World Scenario) ---
# Rules:
# 1. B11 <=> (P12 v P21) converted to CNF:
#    (~B11 v P12 v P21) ^ (~P12 v B11) ^ (~P21 v B11)
# 2. ~B11 (No breeze in square 1,1)

knowledge_base = [
    {"~B11", "P12", "P21"},
    {"~P12", "B11"},
    {"~P21", "B11"},
    {"~B11"},
]

# Query: Prove there is no pit in square 1,2 (~P12)
query = "~P12"

is_proven = pl_resolution(knowledge_base, query)
print(f"\nResult: KB entails '{query}' is {is_proven}")
  
