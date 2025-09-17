from django.contrib import admin
from .models import Profile


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "approved", "tier", "free_generations_remaining", "created_at")
    list_filter = ("approved", "tier")
    search_fields = ("user__username", "user__email")
    actions = [
        "approve_users",
        "set_free_tier",
        "set_pro_tier",
        "reset_free_credits",
    ]

    @admin.action(description="승인 처리")
    def approve_users(self, request, queryset):
        queryset.update(approved=True)

    @admin.action(description="무료 버전으로 변경")
    def set_free_tier(self, request, queryset):
        queryset.update(tier=Profile.TIER_FREE)

    @admin.action(description="Pro 버전으로 변경")
    def set_pro_tier(self, request, queryset):
        queryset.update(tier=Profile.TIER_PRO)

    @admin.action(description="무료 크레딧 10개로 초기화")
    def reset_free_credits(self, request, queryset):
        queryset.update(free_generations_remaining=10)
