import copy

# ==========================================
# 1. AST Node Definitions
# ==========================================
class Expr:
    pass

class Var(Expr):
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return self.name

class Const(Expr):
    def __init__(self, name):
        self.name = name
    def __repr__(self):
        return self.name

class Func(Expr):
    def __init__(self, name, args):
        self.name = name
        self.args = args
    def __repr__(self):
        return f"{self.name}({', '.join(map(str, self.args))})"

class Pred(Expr):
    def __init__(self, name, args):
        self.name = name
        self.args = args
    def __repr__(self):
        return f"{self.name}({', '.join(map(str, self.args))})"

class Not(Expr):
    def __init__(self, op):
        self.op = op
    def __repr__(self):
        return f"~{self.op}"

class And(Expr):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def __repr__(self):
        return f"({self.left} & {self.right})"

class Or(Expr):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def __repr__(self):
        return f"({self.left} | {self.right})"

class Implies(Expr):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def __repr__(self):
        return f"({self.left} -> {self.right})"

class Iff(Expr):
    def __init__(self, left, right):
        self.left = left
        self.right = right
    def __repr__(self):
        return f"({self.left} <-> {self.right})"

class ForAll(Expr):
    def __init__(self, var, op):
        self.var = var
        self.op = op
    def __repr__(self):
        return f"∀{self.var}.{self.op}"

class Exists(Expr):
    def __init__(self, var, op):
        self.var = var
        self.op = op
    def __repr__(self):
        return f"∃{self.var}.{self.op}"


# ==========================================
# 2. CNF Conversion Steps
# ==========================================

# Step 1: Eliminate Biconditionals (<->) and Implications (->)
def eliminate_implications(expr):
    if isinstance(expr, Pred):
        return expr
    if isinstance(expr, Not):
        return Not(eliminate_implications(expr.op))
    if isinstance(expr, And):
        return And(eliminate_implications(expr.left), eliminate_implications(expr.right))
    if isinstance(expr, Or):
        return Or(eliminate_implications(expr.left), eliminate_implications(expr.right))
    if isinstance(expr, Implies):
        # A -> B  ===  ~A | B
        return Or(Not(eliminate_implications(expr.left)), eliminate_implications(expr.right))
    if isinstance(expr, Iff):
        # A <-> B  ===  (~A | B) & (~B | A)
        a = eliminate_implications(expr.left)
        b = eliminate_implications(expr.right)
        return And(Or(Not(copy.deepcopy(a)), copy.deepcopy(b)),
                   Or(Not(copy.deepcopy(b)), copy.deepcopy(a)))
    if isinstance(expr, ForAll):
        return ForAll(expr.var, eliminate_implications(expr.op))
    if isinstance(expr, Exists):
        return Exists(expr.var, eliminate_implications(expr.op))

# Step 2: Move Negations Inward (Negation Normal Form - NNF)
def move_not_inward(expr):
    if isinstance(expr, Pred):
        return expr
    if isinstance(expr, And):
        return And(move_not_inward(expr.left), move_not_inward(expr.right))
    if isinstance(expr, Or):
        return Or(move_not_inward(expr.left), move_not_inward(expr.right))
    if isinstance(expr, ForAll):
        return ForAll(expr.var, move_not_inward(expr.op))
    if isinstance(expr, Exists):
        return Exists(expr.var, move_not_inward(expr.op))
    if isinstance(expr, Not):
        inner = expr.op
        if isinstance(inner, Not):
            # ~~A === A
            return move_not_inward(inner.op)
        if isinstance(inner, And):
            # ~(A & B) === ~A | ~B
            return Or(move_not_inward(Not(inner.left)), move_not_inward(Not(inner.right)))
        if isinstance(inner, Or):
            # ~(A | B) === ~A & ~B
            return And(move_not_inward(Not(inner.left)), move_not_inward(Not(inner.right)))
        if isinstance(inner, ForAll):
            # ~∀x.P === ∃x.~P
            return Exists(inner.var, move_not_inward(Not(inner.op)))
        if isinstance(inner, Exists):
            # ~∃x.P === ∀x.~P
            return ForAll(inner.var, move_not_inward(Not(inner.op)))
        return Not(move_not_inward(inner))

# Step 3: Standardize Variables Apart
var_counter = 0
def standardize_variables(expr, mapping=None):
    global var_counter
    if mapping is None:
        mapping = {}
        
    def substitute_term(term):
        if isinstance(term, Var):
            return Var(mapping.get(term.name, term.name))
        if isinstance(term, Func):
            return Func(term.name, [substitute_term(arg) for arg in term.args])
        return term

    if isinstance(expr, Pred):
        return Pred(expr.name, [substitute_term(arg) for arg in expr.args])
    if isinstance(expr, Not):
        return Not(standardize_variables(expr.op, mapping))
    if isinstance(expr, And):
        return And(standardize_variables(expr.left, mapping), standardize_variables(expr.right, mapping))
    if isinstance(expr, Or):
        return Or(standardize_variables(expr.left, mapping), standardize_variables(expr.right, mapping))
    if isinstance(expr, (ForAll, Exists)):
        var_counter += 1
        new_var = f"{expr.var.name}_{var_counter}"
        new_mapping = mapping.copy()
        new_mapping[expr.var.name] = new_var
        return type(expr)(Var(new_var), standardize_variables(expr.op, new_mapping))

# Step 4: Skolemization (Eliminate Existential Quantifiers)
skolem_counter = 0
def skolemize(expr, universal_vars=None, skolem_map=None):
    global skolem_counter
    if universal_vars is None:
        universal_vars = []
    if skolem_map is None:
        skolem_map = {}

    def replace_term(term):
        if isinstance(term, Var) and term.name in skolem_map:
            return copy.deepcopy(skolem_map[term.name])
        if isinstance(term, Func):
            return Func(term.name, [replace_term(arg) for arg in term.args])
        return term

    if isinstance(expr, Pred):
        return Pred(expr.name, [replace_term(arg) for arg in expr.args])
    if isinstance(expr, Not):
        return Not(skolemize(expr.op, universal_vars, skolem_map))
    if isinstance(expr, And):
        return And(skolemize(expr.left, universal_vars, skolem_map), skolemize(expr.right, universal_vars, skolem_map))
    if isinstance(expr, Or):
        return Or(skolemize(expr.left, universal_vars, skolem_map), skolemize(expr.right, universal_vars, skolem_map))
    if isinstance(expr, ForAll):
        return ForAll(expr.var, skolemize(expr.op, universal_vars + [expr.var], skolem_map))
    if isinstance(expr, Exists):
        skolem_counter += 1
        new_map = skolem_map.copy()
        if not universal_vars:
            # No enclosing ForAll -> Skolem Constant
            new_map[expr.var.name] = Const(f"SK_{skolem_counter}")
        else:
            # Enclosed in ForAll -> Skolem Function of universal variables
            new_map[expr.var.name] = Func(f"sk_{skolem_counter}", copy.deepcopy(universal_vars))
        return skolemize(expr.op, universal_vars, new_map)

# Step 5: Drop Universal Quantifiers
def drop_universal(expr):
    if isinstance(expr, ForAll):
        return drop_universal(expr.op)
    if isinstance(expr, And):
        return And(drop_universal(expr.left), drop_universal(expr.right))
    if isinstance(expr, Or):
        return Or(drop_universal(expr.left), drop_universal(expr.right))
    return expr

# Step 6: Distribute OR over AND
def distribute_or(expr):
    if isinstance(expr, And):
        return And(distribute_or(expr.left), distribute_or(expr.right))
    if isinstance(expr, Or):
        left = distribute_or(expr.left)
        right = distribute_or(expr.right)
        # (A & B) | C  ===  (A | C) & (B | C)
        if isinstance(left, And):
            return And(distribute_or(Or(left.left, copy.deepcopy(right))),
                       distribute_or(Or(left.right, copy.deepcopy(right))))
        # A | (B & C)  ===  (A | B) & (A | C)
        if isinstance(right, And):
            return And(distribute_or(Or(copy.deepcopy(left), right.left)),
                       distribute_or(Or(copy.deepcopy(left), right.right)))
        return Or(left, right)
    return expr

# Master Conversion Pipeline
def to_cnf(expr):
    step1 = eliminate_implications(expr)
    step2 = move_not_inward(step1)
    step3 = standardize_variables(step2)
    step4 = skolemize(step3)
    step5 = drop_universal(step4)
    step6 = distribute_or(step5)
    return step6

# ==========================================
# 3. Example Usage
# ==========================================
if __name__ == "__main__":
    # Statement: ∀x ( P(x) -> ∃y ( Q(x, y) & ~R(y) ) )
    x = Var("x")
    y = Var("y")
    
    fol_statement = ForAll(
        x, 
        Implies(
            Pred("P", [x]),
            Exists(
                y,
                And(
                    Pred("Q", [x, y]),
                    Not(Pred("R", [y]))
                )
            )
        )
    )
    
    print("Original FOL:", fol_statement)
    cnf_result = to_cnf(fol_statement)
    print("CNF Output:  ", cnf_result)
