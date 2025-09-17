from django.urls import path
from . import views


urlpatterns = [
    path("", views.dashboard, name="quiz_dashboard"),
    path("history/", views.history, name="quiz_history"),
    path("result/<int:generation_id>/", views.result, name="quiz_result"),
    path("take/<int:generation_id>/", views.take_quiz, name="quiz_take"),
    path("questions/<int:generation_id>/", views.questions, name="quiz_questions"),
    path("submit/<int:generation_id>/", views.submit_answers, name="quiz_submit"),
]

