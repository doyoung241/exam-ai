from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    TIER_FREE = "free"
    TIER_PRO = "pro"
    TIER_CHOICES = [
        (TIER_FREE, "Free"),
        (TIER_PRO, "Pro"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    approved = models.BooleanField(default=False)
    tier = models.CharField(max_length=10, choices=TIER_CHOICES, default=TIER_FREE)
    free_generations_remaining = models.PositiveIntegerField(default=10)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return f"Profile({self.user.username})"

    @property
    def is_pro(self) -> bool:
        return self.tier == self.TIER_PRO

    def can_generate_more(self) -> bool:
        if self.is_pro:
            return True
        return self.free_generations_remaining > 0


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance: User, created: bool, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    else:
        # Ensure profile exists for existing users
        Profile.objects.get_or_create(user=instance)

# Create your models here.
