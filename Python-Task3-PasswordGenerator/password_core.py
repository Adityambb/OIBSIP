import secrets
import string
from collections import deque

SETS={
    "uppercase":string.ascii_uppercase,
    "lowercase":string.ascii_lowercase,
    "numbers":string.digits,
    "symbols":"!@#$%^&*()-_=+[]{}:;,.?"
}
AMBIGUOUS=set("0OolI1|")
class Generator:
    def __init__(self):
        self.history=deque(maxlen=5)
    def generate(self,length,types,exclude=False):
        try:
            if isinstance(length,bool) or str(length).strip()!=str(int(length)):
                raise ValueError
            n=int(length)
        except (TypeError, ValueError) as exc:
            raise ValueError("Length must be a whole number.") from exc
        if not 8<=n<=128: raise ValueError("Choose a length between 8 and 128.")
        keys=list(dict.fromkeys(types))
        if len(keys)<2 or any(k not in SETS for k in keys):
            raise ValueError("Select at least two valid character types.")
        pools=["".join(c for c in SETS[k] if not exclude or c not in AMBIGUOUS) for k in keys]
        # Ensure each requested type occurs, then shuffle with system-level RNG.
        chars=[secrets.choice(p) for p in pools]
        pool="".join(pools)
        chars.extend(secrets.choice(pool) for _ in range(n-len(chars)))
        secrets.SystemRandom().shuffle(chars)
        password="".join(chars)
        self.history.appendleft(password)
        return password
def strength(length,types):
    if length>=16 and types>=3: return "Strong"
    if length>=12 and types>=2: return "Medium"
    return "Weak"
