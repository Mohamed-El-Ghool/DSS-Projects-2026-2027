from django.contrib.auth import views as auth_views
from django.urls import path

from core import views as v

urlpatterns = [
    path("", v.home, name="home"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("coach/", v.coach_dashboard, name="coach_dashboard"),
    path("coach/squad/", v.squad, name="squad"),
    path("lineup/", v.lineup, name="lineup"),
    path("lineup/api/", v.lineup_api, name="lineup_api"),
    path("opponents/", v.opponents_list, name="opponents"),
    path("opponents/create/", v.opponent_create, name="opponent_create"),
    path("opponents/<int:pk>/edit/", v.opponent_edit, name="opponent_edit"),

    path("players/", v.players_list, name="players"),
    path("players/create/", v.player_create, name="player_create"),
    path("players/<int:pk>/", v.player_profile, name="player_profile"),
    path("players/<int:pk>/edit/", v.player_edit, name="player_edit"),
    path("players/<int:pk>/delete/", v.player_delete, name="player_delete"),

    path("wellness/", v.wellness_page, name="wellness"),
    path("wellness/submit/", v.wellness_submit, name="wellness_submit"),

    path("medical/", v.medical_list, name="medical_list"),
    path("medical/<int:pk>/", v.medical_edit, name="medical_edit"),

    path("matches/", v.matches_list, name="matches"),
    path("matches/create/", v.match_create, name="match_create"),
    path("matches/<int:pk>/edit/", v.match_edit, name="match_edit"),
    path("stats/", v.stats_page, name="stats"),
    path("stats/create/", v.stats_create, name="stats_create"),

    path("insights/", v.insights, name="insights"),
    path("analytics/olap/", v.olap_page, name="olap"),
    path("analytics/cube-data/", v.cube_data, name="cube_data"),
    path("analytics/olap-op/", v.olap_op, name="olap_op"),
    path("analytics/sql/", v.sql_explorer, name="sql_explorer"),

    path("dss/payoff/", v.payoff, name="payoff"),
    path("dss/payoff/edit/", v.payoff_edit, name="payoff_edit"),
]
