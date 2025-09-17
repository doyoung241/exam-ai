from django import forms
from .models import QuizGeneration, UploadedPDF
import json


class QuizGenerationForm(forms.ModelForm):
    num_questions = forms.IntegerField(
        label="문제 개수",
        min_value=1,
        max_value=20,
        initial=5,
        widget=forms.NumberInput(attrs={'min': 1, 'max': 20, 'class': 'form-control'})
    )
    
    class Meta:
        model = QuizGeneration
        fields = ["difficulty", "question_type", "prompt"]


class PDFUploadForm(forms.ModelForm):
    class Meta:
        model = UploadedPDF
        fields = ["file"]


class AnswerForm(forms.Form):
    def __init__(self, *args, **kwargs):
        questions = kwargs.pop("questions", [])
        super().__init__(*args, **kwargs)
        for q in questions:
            field_name = f"q_{q.id}"
            # MCQ with choices
            if q.choices_json:
                try:
                    choices = json.loads(q.choices_json)
                except Exception:
                    choices = []
                self.fields[field_name] = forms.ChoiceField(
                    label=q.text,
                    widget=forms.RadioSelect,
                    choices=[(str(i), c) for i, c in enumerate(choices)],
                    required=True,
                )
            else:
                # OX uses radios, SA uses textarea
                self.fields[field_name] = (
                    forms.ChoiceField(
                        label=q.text,
                        widget=forms.RadioSelect,
                        choices=[("O", "O"), ("X", "X")],
                        required=True,
                    ) if getattr(q.generation, "question_type", "") == "ox" else forms.CharField(
                        label=q.text,
                        widget=forms.Textarea(attrs={"rows": 3}),
                        required=True,
                    )
                )

