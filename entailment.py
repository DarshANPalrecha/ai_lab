import itertools

class PropositionalKB:

  def __init__(self):
    self.sentences = []
    self.symbols = set()

  def tell(self, sentence_func, symbols_used):
    self.sentences.append(sentence_func)
    self.symbols.update(symbols_used)

  def evaluate_kb(self, model):
    return all(sentence(model) for sentence in self.sentences)

  def entails(self, query_func, query_symbols):
    all_symbols = list(self.symbols.union(query_symbols))

    for values in itertools.product([False, True], repeat=len(all_symbols)):
      model = dict(zip(all_symbols, values))

      if self.evaluate_kb(model):
        if not query_func(model):
          return False, model
    return True, None


def IMPLIES(p, q):
  return (not p) or q


def BICONDITIONAL(p, q):
  return p == q


if __name__ == "__main__":
  kb = PropositionalKB()

  kb.tell(lambda m: IMPLIES(m["R"], m["T"]), {"R", "T"})

  kb.tell(lambda m: IMPLIES(m["T"], m["L"]), {"T", "L"})

  kb.tell(lambda m: IMPLIES(m["R"], m["U"]), {"R", "U"})

  kb.tell(lambda m: m["R"], {"R"})

  query_1 = lambda m: m["L"]
  result_1, counterexample_1 = kb.entails(query_1, {"L"})
  print(f"Query 1 (KB |= L): {result_1}")
  if not result_1:
    print(f"  Counterexample: {counterexample_1}")

  query_2 = lambda m: not m["R"]
  result_2, counterexample_2 = kb.entails(query_2, {"R"})
  print(f"Query 2 (KB |= ~R): {result_2}")
  if not result_2:
    print(f"  Counterexample where KB is True: {counterexample_2}")
