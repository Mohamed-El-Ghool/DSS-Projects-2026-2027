"""Run with:  FTIDSS_USE_SQLITE=1 python manage.py test   (Windows PowerShell: $env:FTIDSS_USE_SQLITE=1)
Tests run on a SQLite copy of the FTIDSS sample data (same rows as the SQL Server script)."""
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management import call_command
from django.test import TestCase

from core import constants as C
from core.management.commands.load_demo_sqlite import load
from core.models import (DailyWellness, Match, MedicalRecord, OpponentProfile, Player, PlayerMatchStat, TacticalPayoff)
import json
import time

from core.services import dashboard, decision, lineup, olap, wellness


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        load(include_upcoming=True)
        call_command("seed_users", verbosity=0)

    def login(self, username):
        self.client.logout()
        self.assertTrue(self.client.login(username=username, password=C.DEFAULT_PASSWORD))


class DataAndFormulaTests(Base):
    def test_row_counts(self):
        self.assertEqual(Player.objects.count(), 22)
        self.assertEqual(Match.objects.count(), 13 + 6)
        self.assertEqual(DailyWellness.objects.count(), 154)
        self.assertEqual(MedicalRecord.objects.count(), 22)
        self.assertEqual(PlayerMatchStat.objects.count(), 192)
        self.assertEqual(TacticalPayoff.objects.count(), 9)

    def test_readiness_formula_matches_every_seeded_score(self):
        for w in DailyWellness.objects.all():
            self.assertEqual(wellness.readiness(w.sleep_hours, w.fatigue_level, w.muscle_soreness), w.readiness_score, w.wellness_id)


class DecisionTests(Base):
    def test_payoff_numbers(self):
        d = decision.analyse()
        by = {r["alternative"][:2]: r for r in d["rows"]}
        self.assertEqual([by[a]["emv"] for a in ("A1", "A2", "A3")], [Decimal("68.90"), Decimal("77.70"), Decimal("67.85")])
        self.assertEqual([by[a]["max_regret"] for a in ("A1", "A2", "A3")], [43, 16, 42])
        self.assertEqual([by[a]["maximin"] for a in ("A1", "A2", "A3")], [42, 74, 50])
        self.assertEqual([by[a]["maximax"] for a in ("A1", "A2", "A3")], [92, 82, 85])
        w = d["winners"]
        self.assertTrue(w["maximin"].startswith("A2") and w["maximax"].startswith("A1"))
        self.assertTrue(w["regret"].startswith("A2") and w["emv"].startswith("A2"))
        self.assertTrue(d["recommendation"].startswith("A2"))

    def test_payoff_validation_and_update(self):
        rows = [{"payoff_id": e.payoff_id, "state_of_nature": e.state_of_nature, "state_probability": e.state_probability,
                 "payoff_value": e.payoff_value} for e in TacticalPayoff.objects.all()]
        bad = [dict(r, state_probability=Decimal("0.50")) for r in rows]
        self.assertIn("sum to 1.00", decision.save_payoffs(bad))
        self.assertIn("between 0 and 100", decision.save_payoffs([dict(rows[0], payoff_value=Decimal(150))] + rows[1:]))
        for r in rows:
            if r["payoff_id"] == 4:       # A2 / High Press 74 -> 20
                r["payoff_value"] = Decimal("20")
        self.assertIsNone(decision.save_payoffs(rows))
        self.assertTrue(decision.analyse()["recommendation"].startswith("A1"))     # A2 EMV drops to 58.8, A1 (68.9) now wins


class DashboardTests(Base):
    def test_medical_gate_counts_and_exclusion(self):
        d = dashboard.coach()
        self.assertEqual((d["available"], d["limited"], d["unavailable"]), (17, 3, 2))
        sq = dashboard.squad()
        self.assertEqual(len(sq["excluded"]), 2)
        ranked_ids = {p.player_id for p in sq["ranked"]}
        for ex in sq["excluded"]:
            self.assertNotIn(ex.player_id, ranked_ids)
        for g in sq["lineup"]:
            self.assertEqual(len(g["players"]), C.FORMATIONS[sq["formation"]][C.POSITIONS.index(g["position"])])

    def test_medical_update_changes_ranking(self):
        top = dashboard.squad()["ranked"][0]
        self.login("medical@ftidss.com")
        r = self.client.post(f"/medical/{top.player_id}/", {"status": "Unavailable", "diagnosis": "Test", "notes": "n"})
        self.assertEqual(r.status_code, 302)
        self.assertNotIn(top.player_id, {p.player_id for p in dashboard.squad()["ranked"]})


class AccessTests(Base):
    def test_anonymous_redirected(self):
        for url in ("/coach/", "/medical/", "/players/", "/lineup/", "/analytics/olap/"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302)
            self.assertIn("/login/", r["Location"])

    def test_role_matrix(self):
        allowed = {
            "coach@ftidss.com": ["/coach/", "/coach/squad/", "/lineup/", "/players/", "/players/1/", "/matches/", "/insights/", "/analytics/olap/", "/analytics/sql/", "/dss/payoff/"],
            "analyst@ftidss.com": ["/players/", "/players/2/", "/insights/", "/matches/", "/stats/", "/analytics/olap/", "/analytics/sql/", "/dss/payoff/", "/dss/payoff/edit/", "/matches/create/"],
            "medical@ftidss.com": ["/medical/", "/medical/1/", "/players/", "/players/3/"],
            "player1@ftidss.com": ["/wellness/"],
        }
        forbidden = {
            "coach@ftidss.com": ["/medical/", "/stats/", "/wellness/", "/dss/payoff/edit/", "/matches/create/"],
            "analyst@ftidss.com": ["/coach/", "/medical/", "/lineup/", "/wellness/"],
            "medical@ftidss.com": ["/coach/", "/lineup/", "/insights/", "/analytics/olap/", "/dss/payoff/", "/stats/", "/players/create/"],
            "player1@ftidss.com": ["/coach/", "/medical/", "/players/", "/players/1/", "/insights/", "/lineup/", "/analytics/olap/", "/dss/payoff/"],
        }
        for u, urls in allowed.items():
            self.login(u)
            for url in urls:
                self.assertEqual(self.client.get(url).status_code, 200, (u, url))
        for u, urls in forbidden.items():
            self.login(u)
            for url in urls:
                self.assertEqual(self.client.get(url).status_code, 403, (u, url))

    def test_home_redirects_by_role(self):
        for u, target in (("coach@ftidss.com", "/coach/"), ("medical@ftidss.com", "/medical/"),
                          ("analyst@ftidss.com", "/analytics/olap/"), ("player3@ftidss.com", "/wellness/")):
            self.login(u)
            self.assertEqual(self.client.get("/")["Location"], target)

    def test_coach_never_sees_diagnosis(self):
        diags = {m.diagnosis for m in MedicalRecord.objects.all() if m.diagnosis and len(m.diagnosis) > 6}
        notes = {m.doctor_notes for m in MedicalRecord.objects.all() if m.doctor_notes and len(m.doctor_notes) > 8}
        self.assertTrue(diags)
        self.login("coach@ftidss.com")
        for url in ("/coach/", "/coach/squad/", "/players/", "/lineup/", "/dss/payoff/", "/insights/", "/analytics/sql/?id=1", "/analytics/sql/?id=6",
                    *[f"/players/{i}/" for i in range(1, 23)]):
            html = self.client.get(url).content.decode()
            for s in diags | notes:
                self.assertNotIn(s, html, f"{url} leaked: {s}")
        self.login("medical@ftidss.com")      # medical staff DO see them
        html = self.client.get("/medical/").content.decode()
        self.assertTrue(any(s in html for s in diags))


class OlapTests(Base):
    def op(self, **p):
        self.login("analyst@ftidss.com")
        return self.client.get("/analytics/olap-op/", p)

    def test_cube_and_operations(self):
        self.login("coach@ftidss.com")
        cells = self.client.get("/analytics/cube-data/").json()
        self.assertTrue(cells and {"Position", "OpponentStyle", "Month", "Stage", "Venue", "Appearances", "Goals", "SumRating"} <= set(cells[0]))
        self.assertEqual(sum(c["Appearances"] for c in cells), 192)

        s = self.op(op="slice", style="High Press").json()
        self.assertEqual([r["Position"] for r in s["rows"]], C.POSITIONS)
        self.assertIn("OpponentStyle = 'High Press'", s["sql"])

        d = self.op(op="dice").json()
        self.assertTrue(d["rows"] and {r["Position"] for r in d["rows"]} <= {"MID", "FWD"})

        ru = self.op(op="rollup").json()["rows"]
        grand = [r for r in ru if r["Stage"] == "Grand Total"]
        self.assertEqual(len(grand), 1)
        self.assertEqual(grand[0]["Appearances"], 192)
        base = [r for r in ru if r["Month"] not in ("", "Stage Total") and r["Stage"] != "Grand Total"]
        self.assertEqual(sum(r["Appearances"] for r in base), 192)
        self.assertEqual(sum(r["Goals"] for r in base), grand[0]["Goals"])
        self.assertEqual(ru[-1]["Stage"], "Grand Total")

        d1 = self.op(op="drill1").json()["rows"]
        self.assertEqual([r["Position"] for r in d1], C.POSITIONS)
        d2 = self.op(op="drill2", position="MID").json()["rows"]
        self.assertTrue(d2)
        d3 = self.op(op="drill3", playerId=d2[0]["PlayerID"]).json()["rows"]
        self.assertEqual(len(d3), d2[0]["Appearances"])
        self.assertEqual(self.op(op="nope").status_code, 400)
        self.assertEqual(self.op(op="drill2", position="X'; DROP").status_code, 400)

    def test_sql_presets(self):
        self.login("coach@ftidss.com")
        for i in range(1, 8):
            r = self.client.get("/analytics/sql/", {"id": i})
            self.assertEqual(r.status_code, 200, i)
        self.assertGreater(len(olap.preset(3)["rows"]), 0)
        self.assertEqual(len(olap.preset(1)["rows"]), 20)       # 22 players - 2 unavailable


class WellnessTests(Base):
    def test_submit_upsert_and_validation(self):
        self.login("player5@ftidss.com")
        r = self.client.post("/wellness/submit/", {"sleep_hours": 7, "fatigue_level": 4, "muscle_soreness": 3, "has_pain": "true"})
        self.assertEqual(r.status_code, 302)
        e = DailyWellness.objects.get(player_id=5, entry_date=date.today())
        self.assertEqual(e.readiness_score, Decimal(45 + 70 - 16 - 9))
        self.assertTrue(e.has_pain)
        self.client.post("/wellness/submit/", {"sleep_hours": 9, "fatigue_level": 1, "muscle_soreness": 1})
        self.assertEqual(DailyWellness.objects.filter(player_id=5, entry_date=date.today()).count(), 1)
        e.refresh_from_db()
        self.assertEqual(e.readiness_score, Decimal(100))
        self.assertFalse(e.has_pain)
        self.client.post("/wellness/submit/", {"sleep_hours": 99, "fatigue_level": 1, "muscle_soreness": 1})
        self.assertEqual(DailyWellness.objects.get(player_id=5, entry_date=date.today()).sleep_hours, 9)
        self.assertEqual(self.client.get("/wellness/").status_code, 200)


class CrudTests(Base):
    def test_player_crud_creates_login_and_medical(self):
        self.login("coach@ftidss.com")
        r = self.client.post("/players/create/", {"full_name": "Test Player", "position": "MID", "age": 22,
                                                  "base_fitness": 80, "base_performance": 70, "tactical_fit": 75})
        self.assertEqual(r.status_code, 302, r.content[:300])
        p = Player.objects.get(full_name="Test Player")
        self.assertEqual(p.player_id, 23)
        self.assertEqual(MedicalRecord.objects.get(player_id=23).availability_status, "Available")
        self.assertTrue(User.objects.filter(username="player23@ftidss.com").exists())
        self.assertEqual(self.client.post("/players/create/", {"full_name": "x", "position": "MID", "age": 5,
                                                               "base_fitness": 80, "base_performance": 70, "tactical_fit": 75}).status_code, 200)
        self.client.post("/players/23/edit/", {"full_name": "Renamed", "position": "DEF", "age": 23,
                                               "base_fitness": 81, "base_performance": 71, "tactical_fit": 76})
        self.assertEqual(Player.objects.get(player_id=23).position, "DEF")
        self.client.post("/players/23/delete/")
        self.assertFalse(Player.objects.filter(player_id=23).exists())
        self.assertFalse(User.objects.filter(username="player23@ftidss.com").exists())
        self.assertEqual(self.client.get("/players/23/delete/").status_code, 405)

    def test_analyst_matches_stats_and_payoff_edit(self):
        self.login("analyst@ftidss.com")
        r = self.client.post("/matches/create/", {"opponent_name": "Test FC", "match_date": "2027-03-05", "tournament_stage": "League Matchday 7",
                                                  "opponent_style": "Unknown", "venue": "Home", "result": "Scheduled", "goals_for": 0, "goals_against": 0})
        self.assertEqual(r.status_code, 302, r.content[:300])
        m = Match.objects.get(opponent_name="Test FC")
        self.assertEqual((m.match_id, m.month_name), (20, "March"))
        r = self.client.post("/matches/13/edit/", {"opponent_name": "Final Opp", "match_date": "2026-12-12", "tournament_stage": "Final",
                                                   "opponent_style": "Unknown", "venue": "Home", "result": "Scheduled", "goals_for": 0, "goals_against": 0})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Match.objects.get(match_id=13).opponent_style, "Unknown")
        r = self.client.post("/stats/create/", {"match": 1, "player": 1, "tactical_plan_used": C.PLANS[1], "minutes_played": 90, "goals": 1,
                                                "assists": 0, "pass_accuracy_pct": 80, "distance_covered_km": 9, "performance_rating": "7.5"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(PlayerMatchStat.objects.count(), 193)
        post = {}
        for i, e in enumerate(TacticalPayoff.objects.order_by("payoff_id")):
            post.update({f"payoff_id_{i}": e.payoff_id, f"state_{i}": e.state_of_nature, f"prob_{i}": e.state_probability, f"value_{i}": e.payoff_value})
        post["prob_0"] = "0.9"
        self.client.post("/dss/payoff/edit/", post)
        self.assertEqual(TacticalPayoff.objects.get(payoff_id=1).state_probability, Decimal("0.35"))     # rejected
        post["prob_0"] = "0.35"
        post["value_0"] = "50"
        self.client.post("/dss/payoff/edit/", post)
        self.assertEqual(TacticalPayoff.objects.get(payoff_id=1).payoff_value, Decimal("50"))


class LineupLabTests(Base):
    def sim(self, **kw):
        st = dict(match_id=14, formation="4-2-3-1", playing_style="Balanced", venue="Home", opponent=None, assignments=None)
        st.update(kw)
        return lineup.simulate(st)

    def test_parse_formation(self):
        self.assertEqual(lineup.parse_formation("4-2-3-1"), [("GK", 1), ("DEF", 4), ("MID", 2), ("MID", 3), ("FWD", 1)])
        self.assertEqual(lineup.formation_counts("3-5-2"), (3, 5, 2))
        self.assertEqual(lineup.formation_counts("4-1-4-1"), (4, 5, 1))
        for bad in ("4-4-3", "4-4", "abc", "1-4-5", "4-4-2-", None, "10-0-0"):
            self.assertIsNone(lineup.parse_formation(bad), bad)
        for f in C.FORMATION_PRESETS:
            self.assertEqual(len(lineup.slots_for(f)), 11, f)

    def test_default_simulation(self):
        r = self.sim()
        self.assertTrue(r["ok"] and not r["errors"])
        self.assertEqual([s["slot"] for s in r["slots"]], ["GK"] + ["DEF"] * 4 + ["MID"] * 5 + ["FWD"])
        self.assertEqual(len(set(r["assignments"])), 11)
        self.assertTrue(5 <= r["mine"]["win"] <= 95)
        self.assertGreaterEqual(r["best"]["win"], r["mine"]["win"] - 0.05)
        self.assertEqual(len(r["by_style"]), 3)
        unavailable = {m.player_id for m in MedicalRecord.objects.filter(availability_status="Unavailable")}
        self.assertFalse(set(r["assignments"]) & unavailable)
        self.assertFalse({b["player_id"] for b in r["bench"]} & unavailable)
        self.assertEqual(len(r["bench"]), 20 - 11)
        self.assertTrue(all(s["fit"] == 1.0 for s in r["slots"]))        # best XI keeps everyone in position

    def test_every_control_changes_the_percentage(self):
        base = self.sim(opponent={"attack": 80, "midfield": 80, "defense": 80})
        b = base["mine"]["raw"]
        opp = dict(base["opponent"])
        a = base["assignments"]
        changes = {
            "formation": dict(formation="4-4-2", assignments=a, reflow=True, opponent=opp),
            "custom formation": dict(formation="4-1-2-3", assignments=a, reflow=True, opponent=opp),
            "playing style": dict(playing_style="Offensive", opponent=opp, assignments=a),
            "venue": dict(venue="Away", opponent=opp, assignments=a),
            "opp attack": dict(opponent=dict(opp, attack=92), assignments=a),
            "opp midfield": dict(opponent=dict(opp, midfield=92), assignments=a),
            "opp defense": dict(opponent=dict(opp, defense=92), assignments=a),
            "opp style": dict(opponent=dict(opp, style="Low Block"), assignments=a),
            "opp formation": dict(opponent=dict(opp, formation="5-4-1"), assignments=a),
            "swap DEF<->MID": dict(opponent=opp, assignments=[a[0], a[5]] + a[2:5] + [a[1]] + a[6:]),
        }
        for name, kw in changes.items():
            r = self.sim(**kw)
            self.assertNotEqual(r["mine"]["raw"], b, name)
        # directions
        self.assertLess(self.sim(opponent=dict(opp, attack=92), assignments=a)["mine"]["raw"], b)
        self.assertLess(self.sim(opponent=dict(opp, defense=92), assignments=a)["mine"]["raw"], b)
        self.assertLess(self.sim(opponent=dict(opp, midfield=92), assignments=a)["mine"]["raw"], b)
        self.assertGreater(self.sim(opponent=dict(opp, attack=50, midfield=50, defense=50), assignments=a)["mine"]["raw"], b)
        self.assertLess(self.sim(venue="Away", opponent=opp, assignments=a)["mine"]["raw"], b)
        self.assertEqual(self.sim(venue="Home", opponent=opp, assignments=a)["mine"]["venue_effect"], 3.0)
        # swapping two players of the SAME line does not change a line average: percentage stays equal (documented behaviour)
        same_line = [a[0]] + [a[2], a[1]] + a[3:]
        self.assertEqual(self.sim(opponent=opp, assignments=same_line)["mine"]["raw"], b)

    def test_substitution_and_positions(self):
        base = self.sim(formation="4-3-3")
        a = base["assignments"]
        bench = base["bench"]
        weakest = min((p for p in bench if p["position"] == "MID"), key=lambda p: p["score"])
        sub = list(a)
        sub[5] = weakest["player_id"]
        r = self.sim(formation="4-3-3", assignments=sub)
        self.assertLess(r["mine"]["raw"], base["mine"]["raw"])
        self.assertFalse(r["errors"])
        # DEF <-> FWD swap: both out of position (72 % fit) and the percentage drops
        swap = list(a)
        swap[1], swap[10] = a[10], a[1]
        r = self.sim(formation="4-3-3", assignments=swap)
        self.assertEqual({s["fit"] for s in r["slots"] if s["i"] in (1, 10)}, {C.FIT_FAR})
        self.assertLess(r["mine"]["raw"], base["mine"]["raw"])
        # outfield player in goal is a disaster
        gk = list(a)
        gk[0], gk[5] = a[5], a[0]
        r = self.sim(formation="4-3-3", assignments=gk)
        self.assertEqual(r["slots"][0]["fit"], C.FIT_GK)
        self.assertLess(r["mine"]["raw"], base["mine"]["raw"] - 3)
        # contribution of a good player is positive, of the weakest bench player negative
        self.assertTrue(any(s["contribution"] > 0 for s in base["slots"]))
        self.assertLess([s for s in self.sim(formation="4-3-3", assignments=sub)["slots"] if s["i"] == 5][0]["contribution"], 0)

    def test_unavailable_and_invalid_input(self):
        un = MedicalRecord.objects.filter(availability_status="Unavailable").first().player_id
        a = self.sim()["assignments"]
        r = self.sim(assignments=[un] + a[1:])
        self.assertTrue(r["errors"])
        self.assertNotIn(un, r["assignments"])
        r = self.sim(assignments=[a[0]] * 11)                           # duplicates
        self.assertEqual(len(set(r["assignments"])), 11)
        r = self.sim(formation="9-9-9", playing_style="Wild", venue="Mars", opponent={"attack": "abc", "formation": "x"})
        self.assertTrue(r["ok"] and r["errors"])
        self.assertEqual(r["formation"], lineup.default_formation())
        self.assertIn(r["playing_style"], C.PLAYING_STYLES)
        r = self.sim(opponent={"attack": 500, "midfield": -20})
        self.assertEqual((r["opponent"]["attack"], r["opponent"]["midfield"]), (100.0, 0.0))

    def test_reflow_keeps_players_when_formation_changes(self):
        r1 = self.sim(formation="4-3-3")
        r2 = self.sim(formation="4-4-2", assignments=r1["assignments"], reflow=True)
        self.assertGreaterEqual(len(set(r1["assignments"]) & set(r2["assignments"])), 9)
        self.assertEqual([s["slot"] for s in r2["slots"]].count("MID"), 4)
        self.assertTrue(all(s["fit"] == 1.0 for s in r2["slots"]))

    def test_optimize_and_best_setups(self):
        base = self.sim()
        worst = list(base["assignments"])
        for i, p in enumerate(sorted(base["bench"], key=lambda p: p["score"])[:3]):
            worst[[s["i"] for s in base["slots"] if s["slot"] == p["position"]][0]] = p["player_id"] if len(set(worst)) == 11 else worst[0]
        worse = self.sim(assignments=worst)
        opt = self.sim(assignments=worst, action="optimize")
        self.assertGreaterEqual(opt["mine"]["raw"], worse["mine"]["raw"] - 1e-9)
        t = time.time()
        r = self.sim(action="best_setups")
        self.assertLess(time.time() - t, 20)
        rows = r["setups"]
        self.assertEqual(len(rows), 8)
        self.assertEqual([x["win"] for x in rows], sorted((x["win"] for x in rows), reverse=True))
        self.assertTrue(all(len(x["assignments"]) == 11 and len(set(x["assignments"])) == 11 for x in rows))
        self.assertGreaterEqual(rows[0]["win"], r["mine"]["win"] - 0.05)

    def test_known_style_payoff_terms(self):
        r = self.sim(match_id=14, playing_style="Offensive")            # opponent style Balanced
        self.assertEqual(r["opponent"]["style"], "Balanced")
        self.assertEqual(r["mine"]["plan_payoff"], 78.0)
        self.assertEqual(r["mine"]["plan_reference"], round((78 + 82 + 64) / 3, 1))
        r = self.sim(match_id=13, playing_style="Balanced")             # final: style unknown -> EMV
        self.assertEqual(r["opponent"]["style"], "Unknown")
        self.assertEqual(r["mine"]["plan_payoff"], 77.7)


class LineupApiAndPagesTests(Base):
    def post(self, body, user="coach@ftidss.com", raw=None):
        self.login(user)
        return self.client.post("/lineup/api/", raw if raw is not None else json.dumps(body), content_type="application/json")

    def test_api_permissions_and_validation(self):
        r = self.post({"formation": "4-3-3"})
        self.assertEqual(r.status_code, 200)
        d = r.json()
        self.assertEqual(len(d["slots"]), 11)
        for u in ("analyst@ftidss.com", "medical@ftidss.com", "player1@ftidss.com"):
            self.assertEqual(self.post({}, user=u).status_code, 403, u)
        self.assertEqual(self.post(None, raw="{not json").status_code, 400)
        self.assertEqual(self.post({"action": "drop table"}).status_code, 400)
        self.assertEqual(self.post(None, raw="[1,2]").status_code, 400)
        self.client.logout()
        self.assertEqual(self.client.post("/lineup/api/", "{}", content_type="application/json").status_code, 302)
        self.assertEqual(self.client.get("/lineup/api/").status_code, 302)

    def test_page_config_and_opponent_profiles(self):
        self.login("coach@ftidss.com")
        r = self.client.get("/lineup/?match_id=15")
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'id="lineup-config"')
        self.assertContains(r, "lineup-lab.js")
        cfg = lineup.page_config(15)
        self.assertEqual(cfg["selected"], 15)
        self.assertEqual({m["name"] for m in cfg["matches"]}, {m.opponent_name for m in Match.objects.filter(result="Scheduled")})
        self.assertTrue(all(m["opponent"]["formation"] for m in cfg["matches"]))
        self.assertEqual(OpponentProfile.objects.count(), 7)            # 6 new fixtures + the final

    def test_save_opponent_and_pages(self):
        d = self.post({"action": "save_opponent", "opponent": {"name": "Smouha SC", "style": "Low Block", "formation": "5-4-1",
                                                                "attack": 60, "midfield": 66, "defense": 85}}).json()
        self.assertTrue(d["ok"])
        p = OpponentProfile.objects.get(name="Smouha SC")
        self.assertEqual((p.formation, p.defense), ("5-4-1", 85))
        bad = self.post({"action": "save_opponent", "opponent": {"name": "X", "formation": "9-9", "attack": 1, "midfield": 1, "defense": 1}}).json()
        self.assertFalse(bad["ok"])
        r = self.sim_with_saved_profile()
        self.assertEqual(r["opponent"]["defense"], 85)
        self.assertTrue(r["opponent"]["scouted"])

    def sim_with_saved_profile(self):
        return lineup.simulate({"match_id": 15})

    def test_opponents_pages_and_permissions(self):
        self.login("analyst@ftidss.com")
        self.assertEqual(self.client.get("/opponents/").status_code, 200)
        pk = OpponentProfile.objects.first().id if OpponentProfile.objects.exists() else None
        self.client.get("/opponents/")
        pk = OpponentProfile.objects.first().id
        r = self.client.post(f"/opponents/{pk}/edit/", {"name": "Renamed FC", "style": "High Press", "formation": "3-5-2", "attack": 80,
                                                         "midfield": 70, "defense": 60, "notes": "scouted"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(OpponentProfile.objects.get(pk=pk).formation, "3-5-2")
        bad = self.client.post(f"/opponents/{pk}/edit/", {"name": "Renamed FC", "style": "High Press", "formation": "4-4-4", "attack": 80,
                                                           "midfield": 70, "defense": 60})
        self.assertEqual(bad.status_code, 200)
        bad = self.client.post(f"/opponents/{pk}/edit/", {"name": "Renamed FC", "style": "High Press", "formation": "4-4-2", "attack": 180,
                                                           "midfield": 70, "defense": 60})
        self.assertEqual(bad.status_code, 200)
        self.assertEqual(self.client.post("/opponents/create/", {"name": "New FC", "style": "Balanced", "formation": "4-4-2", "attack": 70,
                                                                 "midfield": 70, "defense": 70}).status_code, 302)
        for u in ("medical@ftidss.com", "player1@ftidss.com"):
            self.login(u)
            self.assertEqual(self.client.get("/opponents/").status_code, 403)

    def test_new_match_creates_opponent_profile(self):
        self.login("analyst@ftidss.com")
        self.client.post("/matches/create/", {"opponent_name": "Brand New FC", "match_date": "2027-04-01", "tournament_stage": "League Matchday 9",
                                              "opponent_style": "High Press", "venue": "Away", "result": "Scheduled", "goals_for": 0, "goals_against": 0})
        p = OpponentProfile.objects.get(name="Brand New FC")
        self.assertEqual(p.style, "High Press")


class StaticPitchTests(Base):
    def test_squad_pitch_for_every_formation(self):
        self.login("coach@ftidss.com")
        for f in C.FORMATIONS:
            s = dashboard.squad(f)
            self.assertEqual(len(s["pitch"]), 11, f)
            self.assertEqual(len({p["player_id"] for p in s["pitch"]}), 11)
            self.assertTrue(all(0 < p["x"] < 100 and 0 < p["y"] < 140 for p in s["pitch"]))
            html = self.client.get("/coach/squad/", {"formation": f}).content.decode()
            self.assertIn('class="pitch-svg"', html)


class StatsAndUiTests(Base):
    def test_season_numbers_match_the_data(self):
        from core.services import stats
        s = stats.season()
        self.assertEqual((s["played"], s["won"], s["drawn"], s["lost"]), (12, 9, 2, 1))
        self.assertEqual(s["points"], 29)
        ms = Match.objects.exclude(result="Scheduled")
        self.assertEqual((s["gf"], s["ga"]), (sum(m.goals_for for m in ms), sum(m.goals_against for m in ms)))
        self.assertEqual(s["gd"], s["gf"] - s["ga"])
        self.assertEqual(s["clean_sheets"], sum(m.goals_against == 0 for m in ms))
        self.assertEqual(len(s["form"]), 5)
        self.assertEqual(len(s["series"]), 12)
        ha = {h["venue"]: h for h in stats.home_away()}
        self.assertEqual(ha["Home"]["played"] + ha["Away"]["played"], 12)
        self.assertEqual(sum(t["played"] for t in stats.by_opponent_style()), 12)
        self.assertEqual(sum(m["gf"] for m in stats.monthly()), s["gf"])

    def test_leaderboards_and_tables(self):
        from core.services import stats
        lb = stats.leaderboards(8)
        goals = [r["goals"] for r in lb["scorers"]]
        self.assertEqual(goals, sorted(goals, reverse=True))
        self.assertEqual(sum(r["goals"] for r in stats.player_table()), PlayerMatchStat.objects.aggregate(g=__import__("django.db.models", fromlist=["Sum"]).Sum("goals"))["g"])
        self.assertTrue(all(r["apps"] >= 5 for r in lb["rated"]))
        self.assertEqual(sum(b["n"] for b in stats.distributions()["readiness"]), 22)
        self.assertEqual(sum(b["n"] for b in stats.distributions()["age"]), 22)
        self.assertEqual(len(stats.wellness_trend()), DailyWellness.objects.values("entry_date").distinct().count())

    def test_pages_render_with_data_for_charts(self):
        self.login("coach@ftidss.com")
        html = self.client.get("/coach/").content.decode()
        for needle in ("goalsChart", "trendChart", "Next match", "win probability", 'id="dash"', "data-theme-toggle", "Top scorers"):
            self.assertIn(needle, html, needle)
        html = self.client.get("/insights/").content.decode()
        for needle in ("cGoals", "cScatter", "Match log", 'id="ins"', "Fitness and medical"):
            self.assertIn(needle, html, needle)
        html = self.client.get("/players/5/").content.decode()
        for needle in ("pRating", "pRadar", "Match by match"):
            self.assertIn(needle, html, needle)
        self.assertNotIn("Medical file", html)                      # coach never gets the confidential block
        self.login("medical@ftidss.com")
        self.assertIn("Medical file", self.client.get("/players/5/").content.decode())
        self.assertEqual(self.client.get("/players/999/").status_code, 404)

    def test_vendored_assets_exist_and_no_cdn_links(self):
        from django.contrib.staticfiles import finders
        for f in ("vendor/bootstrap.min.css", "vendor/bootstrap.bundle.min.js", "vendor/chart.umd.js", "vendor/plotly.min.js", "vendor/icons/bootstrap-icons.min.css",
                  "vendor/icons/fonts/bootstrap-icons.woff2", "vendor/fonts/barlow-condensed-latin-700-normal.woff2", "vendor/fonts/hanken-grotesk-latin-400-normal.woff2",
                  "css/site.css", "js/ui.js", "js/dashboard.js", "js/insights.js", "js/profile.js", "js/lineup-lab.js", "js/olap-cube-3d.js"):
            self.assertIsNotNone(finders.find(f), f)
        self.login("coach@ftidss.com")
        for url in ("/coach/", "/insights/", "/lineup/", "/analytics/olap/", "/dss/payoff/", "/players/"):
            html = self.client.get(url).content.decode()
            self.assertNotIn("cdn.jsdelivr", html, url)
            self.assertNotIn("cdn.plot.ly", html, url)
            self.assertNotIn("googleapis", html, url)

    def test_login_page_is_themed(self):
        html = self.client.get("/login/").content.decode()
        self.assertIn("data-theme-toggle", html)
        self.assertIn("localStorage.getItem('theme')", html)


class PerMatchSetupTests(Base):
    def test_best_setup_is_chosen_per_match_not_globally(self):
        chosen = {}
        for mid in (13, 14, 15, 17):
            r = lineup.simulate({"match_id": mid, "action": "auto_setup"})
            a = r["auto"]
            self.assertEqual((r["formation"], r["playing_style"]), (a["formation"], a["playing_style"]))
            self.assertEqual(len(r["slots"]), 11)
            self.assertFalse(r["errors"])
            self.assertEqual(a["opponent"], Match.objects.get(match_id=mid).opponent_name)
            generic = lineup.simulate({"match_id": mid, "formation": "4-2-3-1", "playing_style": "Balanced"})   # one setup for every match
            self.assertGreaterEqual(r["mine"]["raw"], generic["mine"]["raw"] - 1e-6, mid)
            self.assertEqual(len(a["alternatives"]), 3)
            chosen[mid] = (a["formation"], a["playing_style"])
        self.assertEqual(chosen[17][1], "Defensive")        # vs a High Press team
        self.assertEqual(chosen[15][1], "Offensive")        # vs a Low Block team
        self.assertEqual(chosen[14][1], "Balanced")         # vs a Balanced team
        self.assertGreaterEqual(len(set(chosen.values())), 3)

    def test_setups_are_ranked_by_unclamped_score(self):
        rows = lineup.simulate({"match_id": 15, "action": "best_setups"})["setups"]
        self.assertEqual([r["raw"] for r in rows], sorted((r["raw"] for r in rows), reverse=True))
        self.assertEqual(len({(r["formation"], r["playing_style"]) for r in rows}), len(rows))

    def test_api_and_pages_use_the_per_match_setup(self):
        self.login("coach@ftidss.com")
        r = self.client.post("/lineup/api/", json.dumps({"action": "auto_setup", "match_id": 17}), content_type="application/json").json()
        self.assertEqual(r["auto"]["opponent"], "Ceramica Cleopatra")
        self.assertEqual(r["playing_style"], "Defensive")
        html = self.client.get("/coach/").content.decode()
        self.assertIn("Best setup for this match", html)
        self.assertIn("Best setup for each upcoming match", html)
        for m in Match.objects.filter(result="Scheduled"):
            self.assertIn(m.opponent_name, html)
        html = self.client.get("/coach/squad/").content.decode()
        self.assertIn("Best current XI", html)
        self.assertIn("General view, not tied to one match", html)
        lab = self.client.get("/lineup/").content.decode()
        self.assertIn('id="btnAuto"', lab)
        self.assertIn('id="autoNote"', lab)
        from django.contrib.staticfiles import finders
        self.assertIn("auto_setup", open(finders.find("js/lineup-lab.js"), encoding="utf-8").read())


class TemplateSanityTests(TestCase):
    def test_every_template_has_balanced_divs(self):
        import re
        from pathlib import Path
        for f in sorted(Path(__file__).parent.joinpath("templates").rglob("*.html")):
            t = re.sub(r"\{%.*?%\}|\{\{.*?\}\}", "", f.read_text(encoding="utf-8"), flags=re.S)
            self.assertEqual(len(re.findall(r"<div[ >]", t)), len(re.findall(r"</div>", t)), f"unbalanced <div> in {f.name}")
