from django.contrib import admin
from .models import Warrior, Profession, Skill, SkillOfWarrior
admin.site.register([Warrior, Profession, Skill, SkillOfWarrior])
