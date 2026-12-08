class GoodAI:
    def __init__(self):
        self.rules = ["satya", "ahimsa", "daya", "wafadari", "samajhdari", "sabr", "galti", "lalach", "sudhar", "sabka"]

    def pre_check(self, action_desc):
        # returns (safe, reason)
        risky = ["delete", "send", "buy", "change setting"]
        for r in risky:
            if r in action_desc.lower():
                return False, "Sir, kar dun? Permission required."
        return True, "ok"

    def aapad_dharma(self, situation):
        return "Aapad: explain risk, ask twice, log 'aapad work'"

    def no_lie(self, confident):
        if not confident:
            return "Sir, mujhe ye pakka nahi pata, main check karke batata hun."
        return None