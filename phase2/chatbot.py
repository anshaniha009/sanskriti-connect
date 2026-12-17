"""Phase 2 chatbot logic (no AI API, works offline).

Parts: 1. intent recognition (regex)  2. knowledge base (kb_*.py)
       3. inference engine (inference.py)  4. dialogue: memory, follow-ups, Why?
"""
import re

from inference import backward_chain, forward_chain, substitute, unify
from kb_facts import FACTS as KB_FACTS
from kb_rules import RULES

USER = "user"

# ---------- Part 1: intent recognition + entity extraction ----------
INTEREST_PATTERNS = {
    "painting": r"paint|sketch|drawing|madhubani|warli",
    "kathak": r"kathak|bharatanatyam|odissi|classical dance",
    "contemporary_dance": r"bollywood|contemporary|hip.?hop",
    "singing": r"\bsing|vocal|music",
    "hindustani_music": r"hindustani|carnatic",
    "tabla": r"tabla|guitar|piano|violin|sitar|veena|flute",
    "acting": r"\bact(ing|or)?\b|drama|theatre|theater",
    "filmmaking": r"film|cinematograph|documentar",
    "photography": r"photo",
    "writing": r"writing|poet|poem|author|novel|story",
    "fashion_design": r"fashion|costume",
    "pottery": r"potter|sculpt|handicraft",
}
EDUCATION_PATTERNS = {"class10": r"class\s*10|10th|tenth", "class12": r"class\s*12|12th|twelfth"}

# words that map to a field of the Phase 1 knowledge file (for role / route lookups)
KB_FIELD_WORDS = {
    "classical_folk_performing_arts": r"dance|music|singer|perform|folk|kathak|tabla|classical",
    "visual_arts_crafts": r"paint|craft|sculpt|madhubani|warli|visual art",
    "heritage_museums_archaeology": r"museum|curator|archaeolog|heritage|conservat|archiv",
    "literature_languages_sanskrit_studies": r"sanskrit|literature|translat|manuscript|linguist",
    "film_media_digital_content": r"film|documentary|podcast|youtube|content creator",
    "culture_management_entrepreneurship": r"festival|arts manage|event|cultural entrepreneur",
    "fashion_textile_design": r"fashion|textile|handloom|jewel|costume",
    "culinary_cultural_experiences": r"food|chef|cuisine|culinary|heritage walk",
}
# rule-field names (kb_rules.py) -> Phase 1 field names (kb_facts.py). Stop-gap bridge.
RULE_TO_KB_FIELD = {
    "performing_arts_music": "classical_folk_performing_arts",
    "performing_arts_dance": "classical_folk_performing_arts",
    "visual_arts": "visual_arts_crafts",
    "applied_arts_craft": "visual_arts_crafts",
    "visual_communication_photography": "film_media_digital_content",
    "film_production": "film_media_digital_content",
    "creative_writing_publishing": "literature_languages_sanskrit_studies",
    "fashion_costume_design": "fashion_textile_design",
}
GOALS = {  # words in the question -> goal fact to PROVE with backward chaining
    "bpa": ("route", USER, "bpa_music"),
    "bfa": ("route", USER, "bfa"),
}

DOMAIN_WORDS = r"career|job|course|degree|scholar|art|culture|cultural|heritage|museum|music|dance|film|design|sanskrit|craft"


def pretty(name):
    return str(name).replace("_", " ")


def intent_of(text):
    t = text.lower().strip()
    if re.search(r"python|java\b|\bcode\b|coding|program|weather|politic|recipe|movie review", t):
        return "out_of_domain"
    if re.search(r"\bwhy\b|how did you|explain (that|your)", t):
        return "why"
    if re.search(r"\b(reset|start over|forget (me|everything))\b", t):
        return "reset"
    if re.match(r"(hi|hello|hey|namaste|hii)\b", t):
        return "greeting"
    if re.search(r"\b(roles?|jobs?)\b.*\b(in|for|as)\b|what (jobs|roles)|who can i become", t) and kb_field_of(t):
        return "ask_roles"
    if re.search(r"\broutes?\b|how (do|can) i (start|get into|enter|join)|where (to|can i) (study|learn)|admission", t) and kb_field_of(t):
        return "ask_routes"
    if any(k in t for k in GOALS) and re.search(r"can i (do|join|take|study|get into)|eligible|should i|do i qualify|route", t):
        return "ask_goal"
    if re.search(r"career|option|explore|what can i|suggest|path|job", t) or extract_interests(t):
        return "ask_options"
    if re.search(DOMAIN_WORDS, t):
        return "ask_options"
    return "out_of_domain"


def extract_interests(t):
    return [k for k, p in INTEREST_PATTERNS.items() if re.search(p, t.lower())]


def extract_education(t):
    return [k for k, p in EDUCATION_PATTERNS.items() if re.search(p, t.lower())]


def kb_field_of(t):
    for f, p in KB_FIELD_WORDS.items():
        if re.search(p, t.lower()):
            return f
    return None


# ---------- Part 4: dialogue ----------
class Chatbot:
    def __init__(self):
        self.reset()

    def reset(self):
        self.facts = set()        # what we know about the user (memory)
        self.pending = None       # ('goal', fact) or ('options',) we asked a question for
        self.last_why = None      # explanation for the last answer
        self.last_intent = None

    # -- helpers --
    def _remember(self, text):
        new = []
        for i in extract_interests(text):
            new.append(("interest", USER, i))
        for e in extract_education(text):
            new = [f for f in new if f[0] != "education"]
            self.facts = {f for f in self.facts if f[0] != "education"}  # newest education wins
            new.append(("education", USER, e))
        if re.search(r"completed (a )?bpa|finished (a )?bpa|have (a )?bpa", text.lower()):
            new.append(("completed", USER, "bpa"))
        self.facts.update(new)
        return new

    def _leaves(self, goal, depth=0):
        """Facts we would still need to prove `goal` (used to ask follow-up questions)."""
        if depth > 6 or backward_chain(goal, self.facts, RULES):
            return []
        for head, body in RULES:
            b = unify(goal, head, {})
            if b is None:
                continue
            out = []
            for item in body:
                out += self._leaves(substitute(item, b), depth + 1)
            return out
        return [goal]

    def _question_for(self, leaf):
        if leaf[0] == "education":
            if any(f[0] == "education" for f in self.facts):
                return None  # we know the education and it doesn't fit -> answer NO instead
            return "What is your education level? (e.g. Class 10 or Class 12)"
        if leaf[0] == "interest":
            return f"Are you into {pretty(leaf[2])}? Tell me your interests, e.g. 'I love {pretty(leaf[2])}'."
        if leaf[0] == "completed":
            return f"Have you completed {pretty(leaf[2]).upper()}? Say 'I completed {pretty(leaf[2])}'."
        return None

    def _explain(self, wanted=None):
        known, log = forward_chain(self.facts, RULES)
        lines = []
        for rule_no, b, fact in log:
            if wanted is None or fact in wanted:
                head, body = RULES[rule_no - 1]
                because = " AND ".join(str(substitute(p, b)) for p in body)
                lines.append(f"Rule {rule_no} fired with {b or '{}'}: {because}  =>  {fact}")
        return known, lines

    # -- answers --
    def _answer_options(self):
        interests = [f for f in self.facts if f[0] == "interest"]
        if not interests:
            self.pending = ("options",)
            return "Tell me what you enjoy, e.g. 'I love kathak' or 'I like painting', and I'll find options."
        known, log = forward_chain(self.facts, RULES)
        derived = [f for f in known if f not in self.facts and f[1] == USER]
        if not derived:
            self.last_why = "No rule matched your facts."
            return "I don't have a rule for that interest yet, so I won't guess."
        lines = ["Here is what I can work out from what you told me:"]
        for kind in ("field", "can_explore", "role", "route"):
            for f in sorted(x for x in derived if x[0] == kind):
                label = {"field": "Field", "can_explore": "You can explore", "role": "Possible role", "route": "Route"}[kind]
                lines.append(f"- **{label}:** {pretty(f[2])}")
                kb = RULE_TO_KB_FIELD.get(f[2])
                if kb and kind == "field":
                    roles = [r[1] for r in KB_FACTS if r[0] == "role_in" and r[2] == kb][:4]
                    if roles:
                        lines.append("    - e.g. " + ", ".join(pretty(r) for r in roles))
        _, why = self._explain(set(derived))
        self.last_why = "\n".join(why)
        lines.append("\nAsk **Why?** to see the rules I used.")
        return "\n".join(lines)

    def _answer_goal(self, goal):
        if backward_chain(goal, self.facts, RULES):
            _, why = self._explain()
            self.last_why = f"Goal {goal} was proved by backward chaining.\n" + "\n".join(why)
            self.pending = None
            return f"Yes. From what you told me, **{pretty(goal[2])}** is a route for you. Ask **Why?** for the proof."
        leaves = self._leaves(goal)
        for leaf in leaves:
            q = self._question_for(leaf)
            if q:
                self.pending = ("goal", goal)
                return q
        self.pending = None
        self.last_why = f"Goal {goal} could not be proved. Missing: {', '.join(str(l) for l in leaves)}"
        return (f"I can't prove **{pretty(goal[2])}** from what I know. "
                f"Missing: {', '.join(pretty(' '.join(map(str, l[2:]))) for l in leaves)}.")

    def _answer_kb(self, field, what):
        kind = "role_in" if what == "roles" else "route_in"
        items = [f[1] for f in KB_FACTS if f[0] == kind and f[2] == field]
        self.last_why = f"Looked up facts ('{kind}', X, '{field}') in the knowledge base."
        return f"**{pretty(field).title()}** - {what}:\n" + "\n".join(f"- {pretty(i)}" for i in items)

    def reply(self, text):
        self._remember(text)
        intent = intent_of(text)
        self.last_intent = intent

        # a follow-up we asked for has now been answered -> continue that question
        if self.pending and intent not in ("why", "reset", "greeting"):
            p = self.pending
            if p[0] == "goal":
                return self._answer_goal(p[1])
            if p[0] == "options" and any(f[0] == "interest" for f in self.facts):
                self.pending = None
                return self._answer_options()

        if intent == "reset":
            self.reset()
            return "Okay, I've forgotten everything about you."
        if intent == "greeting":
            return "Namaste! Tell me your interest (e.g. 'I love kathak') and education (e.g. 'I am in class 12')."
        if intent == "why":
            return "Here is my reasoning:\n\n" + (self.last_why or "I haven't answered anything yet.")
        if intent == "ask_roles":
            return self._answer_kb(kb_field_of(text.lower()), "roles")
        if intent == "ask_routes":
            return self._answer_kb(kb_field_of(text.lower()), "routes")
        if intent == "ask_goal":
            goal = next(g for k, g in GOALS.items() if k in text.lower())
            return self._answer_goal(goal)
        if intent == "ask_options":
            return self._answer_options()
        return ("I only know about careers in culture, heritage, arts and creative fields. "
                "Try: 'I love kathak, what can I do?' or 'roles in museums'.")
