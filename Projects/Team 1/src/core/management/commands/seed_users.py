from django.contrib.auth.models import Group, User
from django.core.management.base import BaseCommand

from core.constants import ALL_ROLES, ANALYST, COACH, DEFAULT_PASSWORD, MEDICAL, PLAYER
from core.models import Player, UserProfile


def player_username(pid):
    return f"player{pid}@ftidss.com"


def ensure_user(username, name, role, player_id=None):
    user, created = User.objects.get_or_create(username=username, defaults={"email": username, "first_name": name[:30]})
    if created:
        user.set_password(DEFAULT_PASSWORD)
        user.save()
    user.groups.add(Group.objects.get_or_create(name=role)[0])
    UserProfile.objects.update_or_create(user=user, defaults={"display_name": name, "player_id": player_id})
    return user


class Command(BaseCommand):
    help = "Create the four role groups and the demo accounts (password Pass@123)."

    def handle(self, *args, **opts):
        for r in ALL_ROLES:
            Group.objects.get_or_create(name=r)
        ensure_user("coach@ftidss.com", "Head Coach", COACH)
        ensure_user("medical@ftidss.com", "Team Doctor", MEDICAL)
        ensure_user("analyst@ftidss.com", "Performance Analyst", ANALYST)
        n = 0
        for p in Player.objects.all():
            ensure_user(player_username(p.player_id), p.full_name, PLAYER, p.player_id)
            n += 1
        self.stdout.write(self.style.SUCCESS(f"Roles and accounts ready (3 staff + {n} players). Password: {DEFAULT_PASSWORD}"))
