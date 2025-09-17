from django.db import models
from django.contrib.auth.models import User


class UploadedPDF(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="uploaded_pdfs")
    file = models.FileField(upload_to="pdfs/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_hash = models.CharField(max_length=64, blank=True, help_text="SHA256 hash of file content for deduplication")


class QuizGeneration(models.Model):
    DIFFICULTY_CHOICES = [
        ("easy", "하"),
        ("medium", "중"),
        ("hard", "상"),
    ]
    TYPE_CHOICES = [
        ("multiple_choice", "객관식"),
        ("short_answer", "서술형"),
        ("ox", "OX퀴즈"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="quiz_generations")
    pdf = models.ForeignKey(UploadedPDF, on_delete=models.SET_NULL, null=True, blank=True)
    prompt = models.TextField(blank=True)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default="medium")
    question_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default="multiple_choice")
    created_at = models.DateTimeField(auto_now_add=True)
    used_pages = models.CharField(max_length=500, blank=True, help_text="Comma-separated page numbers used as sources")
    overall_feedback = models.TextField(blank=True)
    weak_sources = models.CharField(max_length=500, blank=True, help_text="Pages or PDFs the user is weak in")


class Question(models.Model):
    generation = models.ForeignKey(QuizGeneration, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    model_answer = models.TextField()
    keywords = models.TextField(blank=True)
    source = models.CharField(max_length=200, blank=True, help_text="pdf filename and page numbers")
    choices_json = models.TextField(blank=True, help_text="JSON array of choices for MCQ")
    correct_index = models.IntegerField(null=True, blank=True, help_text="Index of correct choice for MCQ")


class UserAnswer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="answers")
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    answer_text = models.TextField()
    is_correct = models.BooleanField(default=False)
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class PDFQuestionCache(models.Model):
    """PDF별로 생성된 문제를 캐시하여 중복 생성 방지"""
    file_hash = models.CharField(max_length=64, help_text="SHA256 hash of PDF file content")
    difficulty = models.CharField(max_length=10, choices=QuizGeneration.DIFFICULTY_CHOICES)
    question_type = models.CharField(max_length=20, choices=QuizGeneration.TYPE_CHOICES)
    prompt = models.TextField(blank=True)
    questions_json = models.TextField(help_text="JSON array of generated questions")
    created_at = models.DateTimeField(auto_now_add=True)
    used_count = models.IntegerField(default=1, help_text="Number of times this cache has been used")
    
    class Meta:
        unique_together = ['file_hash', 'difficulty', 'question_type', 'prompt']
