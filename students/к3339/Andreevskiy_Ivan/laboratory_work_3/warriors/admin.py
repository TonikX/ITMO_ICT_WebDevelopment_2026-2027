from django.contrib import admin

from .models import Profession, Skill, SkillOfWarrior, Warrior

for model in (Profession, Skill, Warrior, SkillOfWarrior):
    admin.site.register(model)
