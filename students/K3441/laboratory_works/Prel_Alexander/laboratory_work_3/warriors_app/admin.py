from django.contrib import admin
from .models import Profession, Skill, Warrior, SkillOfWarrior

admin.site.register([Profession, Skill, Warrior, SkillOfWarrior])
