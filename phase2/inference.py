"""Phase 2 skeleton (empty on purpose). YOU write unify, forward_chain, backward_chain.
Representation: a fact is a tuple like ('interest', 'ananya', 'kathak').
Variables are strings starting with '?', e.g. ('interest', '?x', 'kathak').
A rule is (head, body): head is one pattern, body is a list of patterns.
"""
from kb_facts import FACTS
# ---- test facts about a user ----
FACTS = list(FACTS) + [
    ('interest', 'ananya', 'kathak'),
    ('education', 'ananya', 'class12'),
]

def is_var(x):
    return isinstance(x, str) and x.startswith('?')
def unify(a, b, bindings=None):
    """Try to match pattern a with pattern b.
    Input : two patterns (tuples) and the bindings so far (dict).
    Output: updated bindings dict, or None if they cannot match.
    Example: unify(('interest','?x','kathak'), ('interest','ananya','kathak'))
             -> {'?x': 'ananya'}
    """
    # TODO: write this yourself
    if bindings is None:
        bindings = {}
    if a == b:
        return bindings
    if is_var(a):
        if a in bindings:
            return unify(bindings[a], b, bindings)
        new = dict(bindings)
        new[a] = b
        return new
    if is_var(b):
        return unify(b, a, bindings)
    
    if isinstance(a, tuple) and isinstance(b, tuple):
        if len(a) != len(b):
            return None
        for x, y in zip(a, b):
            bindings = unify(x, y, bindings)
            if bindings is None:
                return None
        return bindings
    return None
def match_body(body, known, bindings):
    if not body:
        yield bindings
        return
    for fact in list(known):
        b = unify(body[0], fact, bindings)
        if b is not None:
            yield from match_body(body[1:], known, b)


def forward_chain(facts, rules):
    """Start from facts, fire rules whose body is fully satisfied, add new facts,
    repeat until nothing new. Output: set of all facts + a log of which rule fired."""
    known = set(facts)
    log = []
    changed = True
    while changed:
        changed = False
        for i, (head, body) in enumerate(rules, start=1):
            for b in list(match_body(body, known, {})):
                # YOU: new = the head with bindings b filled in (use substitute)
                # YOU: if new is not already in known:
                #          add it to known, append (i, b, new) to log, set changed = True
                                new = substitute(head, b)
                                if new not in known:
                                    known.add(new)
                                    log.append((i, b, new))
                                    changed = True
    return known, log
def substitute(pattern, bindings):
    """Replace bound ?variables in a pattern with their values."""
    result = []
    for item in pattern:
        if is_var(item) and item in bindings:
            result.append(bindings[item])
        else:
            result.append(item)
    return tuple(result)

def backward_chain(goal, facts, rules, bindings=None):
    """Start from goal. Find rules whose head unifies with goal; prove each body
    item as a sub-goal. Output: True/False (and the rules used, for 'Why?')."""
    if bindings is None:
        bindings = {}
    for fact in facts:
        b = unify(goal, fact, bindings)
        if b is not None:
            return True
    for head, body in rules:
        b = unify(goal, head, bindings)
        if b is None:
            continue
        ok = True
        for item in body:
            if not backward_chain(substitute(item, b), facts, rules, b):
                ok = False
                break
        if ok:
            return True
    return False


if __name__ == "__main__":
    from kb_rules import RULES, TEST_FACTS
    facts = TEST_FACTS

    print(backward_chain(('field', 'ananya', 'performing_arts_music'), facts, RULES))
    print(backward_chain(('route', 'ananya', 'bpa_music'), facts, RULES))
    print(backward_chain(('route', 'meera', 'bpa_music'), facts, RULES))

    known, log = forward_chain(TEST_FACTS, RULES)
    print("route ananya bpa_music derived:", ('route', 'ananya', 'bpa_music') in known)
    print("route meera bpa_music derived:", ('route', 'meera', 'bpa_music') in known)
    for entry in log:
        print(entry)