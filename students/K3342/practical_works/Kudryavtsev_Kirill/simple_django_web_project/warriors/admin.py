from django.contrib import admin

from .models import Profession, Skill, Warrior, WarriorSkill


class WarriorSkillInline(admin.TabularInline):
    model = WarriorSkill
    extra = 1


@admin.register(Warrior)
class WarriorAdmin(admin.ModelAdmin):
    list_display = ['name', 'race', 'level', 'profession']
    inlines = [WarriorSkillInline]


admin.site.register(Profession)
admin.site.register(Skill)
