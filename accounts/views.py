from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Profile
from django.core.mail import send_mail


@staff_member_required
def admin_dashboard(request):
	profiles = Profile.objects.select_related("user").order_by("-created_at")
	if request.method == "POST":
		action = request.POST.get("action")
		ids = request.POST.getlist("ids")
		qs = Profile.objects.filter(id__in=ids)
		if action == "approve":
			qs.update(approved=True)
			messages.success(request, "선택한 사용자를 승인했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] 계정이 승인되었습니다",
						"관리자에 의해 계정이 승인되어 서비스를 이용하실 수 있습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		elif action == "set_free":
			qs.update(tier=Profile.TIER_FREE)
			messages.success(request, "무료 버전으로 설정했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] 요금제가 무료로 변경되었습니다",
						"요금제가 무료(10회)로 설정되었습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		elif action == "set_pro":
			qs.update(tier=Profile.TIER_PRO)
			messages.success(request, "Pro 버전으로 설정했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] Pro 요금제로 업그레이드되었습니다",
						"요금제가 Pro(무제한)로 변경되었습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		elif action == "reset_credits":
			qs.update(free_generations_remaining=10)
			messages.success(request, "무료 크레딧을 10으로 초기화했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] 무료 크레딧이 초기화되었습니다",
						"무료 생성 횟수가 10회로 초기화되었습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		elif action == "set_credits_10":
			qs.update(free_generations_remaining=10)
			messages.success(request, "무료 크레딧을 10회로 설정했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] 무료 크레딧이 10회로 설정되었습니다",
						"무료 생성 횟수가 10회로 설정되었습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		elif action == "set_credits_5":
			qs.update(free_generations_remaining=5)
			messages.success(request, "무료 크레딧을 5회로 설정했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] 무료 크레딧이 5회로 설정되었습니다",
						"무료 생성 횟수가 5회로 설정되었습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		elif action == "set_credits_1":
			qs.update(free_generations_remaining=1)
			messages.success(request, "무료 크레딧을 1회로 설정했습니다.")
			for p in qs.select_related("user"):
				if p.user.email:
					send_mail(
						"[Exam AI] 무료 크레딧이 1회로 설정되었습니다",
						"무료 생성 횟수가 1회로 설정되었습니다.",
						None,
						[p.user.email],
						fail_silently=True,
					)
		return redirect("admin_dashboard")
	return render(request, "accounts/admin_dashboard.html", {"profiles": profiles})


def signup_success(request):
	return render(request, "account/signup_success.html")
