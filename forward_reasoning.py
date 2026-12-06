import itertools

# --- 1. Data Structures for FOL ---

class Term:
    def __init__(self, name, is_var=False):
        self.name = name
        self.is_var = is_var

    def __repr__(self):
        return self.name

    def __eq__(self, other):
        return isinstance(other, Term) and self.name == other.name and self.is_var == other.is_var

    def __hash__(self):
        return hash((self.name, self.is_var))


class Predicate:
    def __init__(self, name, args):
        self.name = name
        self.args = tuple(args)  # Tuple of Terms

    def __repr__(self):
        args_str = ", ".join(map(str, self.args))
        return f"{self.name}({args_str})"

    def __eq__(self, other):
        return isinstance(other, Predicate) and self.name == other.name and self.args == other.args

    def __hash__(self):
        return hash((self.name, self.args))


class Rule:
    def __init__(self, premises, conclusion):
        self.premises = premises      # List of Predicates (ANDed together)
        self.conclusion = conclusion  # Single Predicate

    def __repr__(self):
        prem_str = " ∧ ".join(map(str, self.premises))
        return f"{prem_str} => {self.conclusion}"


# --- 2. Unification & Substitution Logic ---

def unify(x, y, theta=None):
    """Unifies two terms, predicates, or lists of terms."""
    if theta is None:
        theta = {}
    if theta is False:
        return False
    if x == y:
        return theta
    if isinstance(x, Term) and x.is_var:
        return unify_var(x, y, theta)
    if isinstance(y, Term) and y.is_var:
        return unify_var(y, x, theta)
    if isinstance(x, Predicate) and isinstance(y, Predicate):
        if x.name != y.name or len(x.args) != len(y.args):
            return False
        return unify(x.args, y.args, theta)
    if isinstance(x, (list, tuple)) and isinstance(y, (list, tuple)):
        if len(x) != len(y):
            return False
        for a, b in zip(x, y):
            theta = unify(a, b, theta)
            if theta is False:
                return False
        return theta
    return False


def unify_var(var, x, theta):
    if var in theta:
        return unify(theta[var], x, theta)
    if isinstance(x, Term) and x in theta:
        return unify(var, theta[x], theta)
    # Create a copy to avoid mutating previous states
    new_theta = theta.copy()
    new_theta[var] = x
    return new_theta


def substitute(predicate, theta):
    """Applies variable substitutions to a predicate."""
    new_args = []
    for arg in predicate.args:
        while arg.is_var and arg in theta:
            arg = theta[arg]
        new_args.append(arg)
    return Predicate(predicate.name, new_args)


# --- 3. Forward Chaining Engine ---

def fol_fc_ask(kb_facts, kb_rules, query):
    """
    Forward Chaining algorithm for First-Order Logic.
    Returns the substitution dictionary if the query is proven, else False.
    """
    facts = set(kb_facts)
    
    # Check if query is already satisfied by initial facts
    for fact in facts:
        theta = unify(fact, query)
        if theta is not False:
            return theta

    iteration = 1
    while True:
        new_facts = set()
        print(f"\n--- Iteration {iteration} ---")
        
        for rule in kb_rules:
            # Find all possible combinations of known facts matching the rule's premises
            possible_fact_combos = itertools.product(facts, repeat=len(rule.premises))
            
            for fact_combo in possible_fact_combos:
                theta = {}
                for premise, fact in zip(rule.premises, fact_combo):
                    theta = unify(premise, fact, theta)
                    if theta is False:
                        break
                
                if theta is not False:
                    inferred = substitute(rule.conclusion, theta)
                    if inferred not in facts and inferred not in new_facts:
                        print(f"Inferred: {inferred}  [using {rule}]")
                        new_facts.add(inferred)
                        
                        # Check if the newly inferred fact proves the query
                        query_theta = unify(inferred, query)
                        if query_theta is not False:
                            return query_theta

        if not new_facts:
            return False  # Fixed point reached; query cannot be proven
            
        facts.update(new_facts)
        iteration += 1


# --- 4. Knowledge Base Setup & Execution ---

if __name__ == "__main__":
    # Define Constants (is_var=False)
    west = Term("West")
    nono = Term("Nono")
    m1 = Term("M1")
    america = Term("America")

    # Define Variables (is_var=True)
    x = Term("x", is_var=True)
    y = Term("y", is_var=True)
    z = Term("z", is_var=True)

    # Initial Facts in the Knowledge Base
    facts = [
        Predicate("American", [west]),
        Predicate("Enemy", [nono, america]),
        Predicate("Owns", [nono, m1]),
        Predicate("Missile", [m1])
    ]

    # Inference Rules (Horn Clauses)
    rules = [
        # Rule 1: Missile(x) => Weapon(x)
        Rule([Predicate("Missile", [x])], Predicate("Weapon", [x])),
        
        # Rule 2: Enemy(x, America) => Hostile(x)
        Rule([Predicate("Enemy", [x, america])], Predicate("Hostile", [x])),
        
        # Rule 3: Missile(x) ∧ Owns(Nono, x) => Sells(West, x, Nono)
        Rule([Predicate("Missile", [x]), Predicate("Owns", [nono, x])], 
             Predicate("Sells", [west, x, nono])),
             
        # Rule 4: American(x) ∧ Weapon(y) ∧ Sells(x, y, z) ∧ Hostile(z) => Criminal(x)
        Rule([
            Predicate("American", [x]),
            Predicate("Weapon", [y]),
            Predicate("Sells", [x, y, z]),
            Predicate("Hostile", [z])
        ], Predicate("Criminal", [x]))
    ]

    # Query to prove: Is West a Criminal?
    query = Predicate("Criminal", [west])

    print("Initial Facts:", facts)
    print("Query:", query)

    result = fol_fc_ask(facts, rules, query)

    print("\n--- Result ---")
    if result is not False:
        print(f"SUCCESS: Query {query} is PROVEN! (Substitutions: {result})")
    else:
        print(f"FAILURE: Query {query} cannot be proven.")
