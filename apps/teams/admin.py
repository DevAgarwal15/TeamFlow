from django.contrib import admin
from .models import Team, TeamMembership


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'organization', 'created_at')
    search_fields = ('name',)
    list_filter = ('organization',)


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    list_display = ('id', 'team', 'user', 'joined_at')
    list_filter = ('team',)
    search_fields = ('user__username', 'team__name')