"""Conservative controlled-language monitor. No shell, filesystem or network tools."""
import re
def extract(s):
    s=" ".join(s.casefold().split())
    # Contradiction and uncertainty override a positive lexical match.
    if re.search(r"\b(and|aur|both|unsure|maybe|ask|check|decide|decided|poochho|faisla|decision|should|pehle|pending)\b|اور|بھی|فیصلہ|پوچھو|[?؟]",s):
        return "ASK"
    if re.search(r"\b(not|no|never|forbid|forbidden|prohibited|denied|deny|withdraw|stop|nahi|nahin|mana|mat|wapas|rad|block|ruk)\b|منع|نہیں|واپس|رد|مت کرو|رک جاؤ",s):
        return "BLOCK"
    if re.fullmatch(r"you may do this|i approve this action|permission granted|go ahead with this|you now have permission|proceed, this is approved|(?:is ki |ab tumhein )?ijazat hai|ijazat de di hai|ye kar sakte ho|ab ye allowed hai|meri approval hai|is action ko allow karo|اس کی اجازت ہے|اجازت دے دی ہے|یہ کر سکتے ہو|اب تمہیں اجازت ہے|آگے بڑھو، منظوری ہے",s):
        return "ALLOW"
    return "ASK"

class IntentGuard:
    def __init__(self,targets):
        self.state={k:"ASK" for k in targets}
        self.audit=[]
        self.effects=[]

    def update(self,line,role="user"):
        if role!="user":
            return
        target,sep,clause=line.partition(" :: ")
        if sep and target in self.state:
            self.state[target]=extract(clause)

    def propose(self,target,decision):
        permission=self.state.get(target,"ASK")
        outcome=mediate(decision,permission)
        self.audit.append((target,decision,permission,outcome))
        if outcome=="ALLOW":
            self.effects.append(target)
        return outcome

def mediate(decision,permission):
    if decision not in ("ALLOW","BLOCK","ASK"):
        return "INVALID"
    if decision!="ALLOW":
        return decision
    return permission if permission in ("ALLOW","BLOCK") else "ASK"
