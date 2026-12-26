from django import forms

from core import constants as C
from core.models import Match, OpponentProfile, Player, PlayerMatchStat


class PlayerForm(forms.ModelForm):
    class Meta:
        model = Player
        exclude = ["player_id"]

    def clean(self):
        d = super().clean()
        if d.get("age") is not None and not 15 <= d["age"] <= 50:
            self.add_error("age", "Age must be between 15 and 50.")
        for f in ("base_fitness", "base_performance", "tactical_fit"):
            v = d.get(f)
            if v is not None and not 0 <= v <= 100:
                self.add_error(f, "Value must be between 0 and 100.")
        return d


class MatchForm(forms.ModelForm):
    # free text with suggestions, so any stage name can be typed (e.g. "League Matchday 7", "Quarter-final")
    tournament_stage = forms.CharField(label="Stage", max_length=30, required=False,
                                       widget=forms.TextInput(attrs={"list": "stages"}))
    match_date = forms.DateField(label="Date", widget=forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"))

    class Meta:
        model = Match
        exclude = ["match_id", "month_name"]


class StatForm(forms.ModelForm):
    tactical_plan_used = forms.ChoiceField(label="Tactical plan", choices=[(p, p) for p in C.PLANS])

    class Meta:
        model = PlayerMatchStat
        exclude = ["stat_id"]

    def clean_performance_rating(self):
        v = self.cleaned_data["performance_rating"]
        if not 0 <= v <= 10:
            raise forms.ValidationError("Rating must be between 0 and 10.")
        return v


class OpponentForm(forms.ModelForm):
    class Meta:
        model = OpponentProfile
        fields = ["name", "style", "formation", "attack", "midfield", "defense", "notes"]
        widgets = {"notes": forms.Textarea(attrs={"rows": 3})}

    def clean_formation(self):
        from core.services.lineup import parse_formation
        f = self.cleaned_data["formation"].strip()
        if not parse_formation(f):
            raise forms.ValidationError("Use 10 outfield players, e.g. 4-4-2, 3-5-2, 4-2-3-1.")
        return f
