"""Non-normative OCS editorial hints. They never alter categories or validity."""
import re

VAGUE = re.compile(r"(?:changed|updated|adjusted|modified|tweaked|improved)(?:\s+(?:the\s+)?(?:things|stuff|code|functionality|behavior|behaviour|settings|some(?:thing| things)|various items|miscellaneous items|api|configuration|system|logic|implementation))?|(?:various|minor|miscellaneous|some|general)\s+(?:changes|updates|improvements|fixes)|changes|updates|tweaks", re.IGNORECASE | re.ASCII)
COMPAT = re.compile(r"\b(?:breaking(?:[ -]change)?|incompatib\w*|no longer|removed|requires?\s+(?:now|migration|manual|a new|the new)|now\s+(?:requires?|mandatory|required)|renamed|changed\s+(?:the\s+)?default|new\s+default)\b", re.IGNORECASE | re.ASCII)


def changed_hint(category, description):
    if category.lower() != "changed" or not isinstance(description, str):
        return None
    if COMPAT.search(description):
        return "Review compatibility: this Changed entry may need Breaking, Removed or Migration."
    if VAGUE.fullmatch(re.sub(r"^[A-Za-z0-9._/-]{1,120}: ", "", description.strip().rstrip(".!?").strip())):
        return "Specify what changed, who is affected and whether action is required."
    return None
