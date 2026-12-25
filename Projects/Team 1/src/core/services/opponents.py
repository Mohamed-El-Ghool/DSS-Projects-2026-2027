"""Opponent scouting profiles: ratings, style and formation of the next opponents (editable)."""
from core import constants as C
from core.models import Match, OpponentProfile


def default_ratings(style, name=""):
    a, m, d = C.OPPONENT_DEFAULTS.get(style, C.OPPONENT_DEFAULTS["Unknown"])
    v = (sum(map(ord, name)) % 7) - 3 if name else 0       # tiny deterministic variation so placeholders differ
    return a + v, m, d - v // 2


def ensure_profiles():
    """Create a placeholder profile for every opponent of an upcoming match that has none yet."""
    for m in Match.objects.filter(result="Scheduled"):
        if not OpponentProfile.objects.filter(name__iexact=m.opponent_name).exists():
            style = m.opponent_style if m.opponent_style in C.STYLES else "Unknown"
            a, mid, d = default_ratings(style, m.opponent_name)
            OpponentProfile.objects.create(name=m.opponent_name, style=style, attack=a, midfield=mid, defense=d)


def profile_dict(p):
    return {"name": p.name, "style": p.style, "formation": p.formation, "attack": p.attack, "midfield": p.midfield,
            "defense": p.defense, "scouted": True, "notes": p.notes}


def profile_for(name, style_hint="Unknown"):
    p = OpponentProfile.objects.filter(name__iexact=name).first() if name else None
    if p:
        return profile_dict(p)
    style = style_hint if style_hint in C.STYLES else "Unknown"
    a, m, d = default_ratings(style, name or "")
    return {"name": name or "Unknown opponent", "style": style, "formation": "4-4-2", "attack": a, "midfield": m,
            "defense": d, "scouted": False, "notes": ""}


def save_profile(data):
    """Create/update a profile from the Lineup Lab's current opponent settings."""
    from core.services.lineup import parse_formation
    name = (data.get("name") or "").strip()
    if not name:
        return "Opponent name is required."
    if not parse_formation(data.get("formation")):
        return "Invalid formation."
    try:
        vals = {k: int(max(0, min(100, float(data[k])))) for k in ("attack", "midfield", "defense")}
    except (KeyError, TypeError, ValueError):
        return "Ratings must be numbers between 0 and 100."
    style = data.get("style") if data.get("style") in C.STYLES + ["Unknown"] else "Unknown"
    OpponentProfile.objects.update_or_create(name=name, defaults=dict(style=style, formation=data["formation"], **vals))
    return None
