from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.contrib import messages
from .models import QuizGeneration, UploadedPDF, Question, UserAnswer, PDFQuestionCache
from .forms import QuizGenerationForm, AnswerForm
import fitz
from .services import generate_questions_from_context, grade_answers_and_feedback
from django.http import HttpResponse
import csv
import hashlib
import json


def calculate_file_hash(file_path):
    """PDF 파일의 SHA256 해시를 계산합니다."""
    hash_sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_sha256.update(chunk)
    return hash_sha256.hexdigest()


def get_cached_questions(file_hash, difficulty, question_type, prompt, num_questions):
    """캐시에서 문제를 가져옵니다."""
    try:
        cache = PDFQuestionCache.objects.get(
            file_hash=file_hash,
            difficulty=difficulty,
            question_type=question_type,
            prompt=prompt
        )
        questions = json.loads(cache.questions_json)
        # 요청한 개수만큼 반환 (최대 캐시된 개수)
        return questions[:num_questions]
    except PDFQuestionCache.DoesNotExist:
        return None


def save_questions_to_cache(file_hash, difficulty, question_type, prompt, questions):
    """생성된 문제를 캐시에 저장합니다."""
    try:
        # 기존 캐시가 있는지 확인
        cache_obj = PDFQuestionCache.objects.get(
            file_hash=file_hash,
            difficulty=difficulty,
            question_type=question_type,
            prompt=prompt
        )
        # 이미 존재하는 경우 사용 횟수만 증가
        cache_obj.used_count += 1
        cache_obj.save()
    except PDFQuestionCache.DoesNotExist:
        # 새로 생성
        PDFQuestionCache.objects.create(
            file_hash=file_hash,
            difficulty=difficulty,
            question_type=question_type,
            prompt=prompt,
            questions_json=json.dumps(questions, ensure_ascii=False),
            used_count=1
        )


@login_required
def dashboard(request):
    profile = getattr(request.user, "profile", None)
    if not profile or not profile.approved:
        return render(request, "pending_approval.html")

    if request.method == "POST":
        form = QuizGenerationForm(request.POST, request.FILES)
        if form.is_valid():
            if not profile.can_generate_more():
                messages.error(request, "무료 생성 횟수를 모두 사용했습니다.")
                return redirect("quiz_dashboard")

            # Handle multiple PDF uploads
            uploaded_pdfs = []
            file_hashes = []
            
            for pdf_file in request.FILES.getlist("pdfs"):
                uploaded_pdf = UploadedPDF.objects.create(user=request.user, file=pdf_file)
                uploaded_pdfs.append(uploaded_pdf)
                
                # Calculate file hash for caching
                file_hash = calculate_file_hash(uploaded_pdf.file.path)
                file_hashes.append(file_hash)
                
                # Update PDF with hash if not already set
                if not uploaded_pdf.file_hash:
                    uploaded_pdf.file_hash = file_hash
                    uploaded_pdf.save()

            difficulty = form.cleaned_data["difficulty"]
            question_type = form.cleaned_data["question_type"]
            prompt = form.cleaned_data.get("prompt", "")
            num_questions = form.cleaned_data.get("num_questions", 5)
            
            # 무료 사용자의 경우 남은 횟수로 제한
            if not profile.is_pro:
                max_questions = profile.free_generations_remaining
                if num_questions > max_questions:
                    num_questions = max_questions
                    messages.warning(request, f"무료 사용자는 최대 {max_questions}개까지만 생성할 수 있습니다. {num_questions}개로 조정되었습니다.")

            # Check cache for questions (use first PDF's hash as primary key)
            primary_hash = file_hashes[0] if file_hashes else None
            questions_payload = None
            
            if primary_hash:
                questions_payload = get_cached_questions(primary_hash, difficulty, question_type, prompt, num_questions)
            
            if not questions_payload:
                # Extract text with page numbers from all PDFs
                all_pages_text = []
                for uploaded_pdf in uploaded_pdfs:
                    doc = fitz.open(uploaded_pdf.file.path)
                    for page_index in range(len(doc)):
                        page = doc.load_page(page_index)
                        text = page.get_text("text")
                        all_pages_text.append({
                            "pdf": uploaded_pdf.file.name,
                            "page": page_index + 1, 
                            "text": text
                        })
                    doc.close()

                combined_context = "\n\n".join([f"[{p['pdf']} p{p['page']}] {p['text']}" for p in all_pages_text])[:120000]

                # Generate questions via service
                questions_payload = generate_questions_from_context(
                    combined_context, difficulty, question_type, prompt, num_questions
                )
                
                # Save to cache for future use
                if primary_hash and questions_payload:
                    save_questions_to_cache(primary_hash, difficulty, question_type, prompt, questions_payload)

            generation = QuizGeneration.objects.create(
                user=request.user,
                pdf=uploaded_pdfs[0] if uploaded_pdfs else None,  # Keep first PDF for backward compatibility
                prompt=prompt,
                difficulty=difficulty,
                question_type=question_type,
                used_pages=",".join({str(item.get("source_pages", "1")) for item in questions_payload}),
            )

            import json
            for item in questions_payload:
                Question.objects.create(
                    generation=generation,
                    text=item.get("question", ""),
                    model_answer=item.get("model_answer", ""),
                    keywords=item.get("keywords", ""),
                    source=f"{uploaded_pdf.file.name} p.{item.get('source_pages', '1')}",
                    choices_json=json.dumps(item.get("choices", [])) if item.get("choices") else "",
                    correct_index=item.get("correct_index"),
                )

            if not profile.is_pro:
                # 실제 생성된 문제 개수만큼 토큰 차감
                questions_created = len(questions_payload)
                if profile.free_generations_remaining >= questions_created:
                    profile.free_generations_remaining -= questions_created
                    profile.save()
                    print(f"무료 사용자 토큰 차감: {questions_created}개 (남은 토큰: {profile.free_generations_remaining})")
                else:
                    print(f"토큰 부족: 요청 {questions_created}개, 보유 {profile.free_generations_remaining}개")

            if not profile.is_pro:
                messages.success(request, f"{questions_created}개의 문제가 생성되었습니다. (토큰 {questions_created}개 사용, 남은 토큰: {profile.free_generations_remaining}개)")
            else:
                messages.success(request, f"{questions_created}개의 문제가 생성되었습니다.")
            return redirect("quiz_questions", generation_id=generation.id)
    else:
        form = QuizGenerationForm()
        # 무료 사용자의 경우 최대 문제 개수 제한
        if not profile.is_pro:
            max_questions = profile.free_generations_remaining
            if max_questions < 20:  # 기본 최대값이 20이므로
                form.fields['num_questions'].widget.attrs['max'] = max_questions
                form.fields['num_questions'].max_value = max_questions

    return render(request, "quizzes/dashboard.html", {"profile": profile, "form": form})


@login_required
def history(request):
    qs = QuizGeneration.objects.filter(user=request.user)
    qtype = request.GET.get("type")
    diff = request.GET.get("difficulty")
    start = request.GET.get("start")
    end = request.GET.get("end")
    if qtype:
        qs = qs.filter(question_type=qtype)
    if diff:
        qs = qs.filter(difficulty=diff)
    if start:
        qs = qs.filter(created_at__date__gte=start)
    if end:
        qs = qs.filter(created_at__date__lte=end)

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = "attachment; filename=history.csv"
        writer = csv.writer(response)
        writer.writerow(["created_at", "difficulty", "type", "used_pages", "pdf", "prompt"])
        for g in qs.order_by("-created_at"):
            writer.writerow([
                g.created_at.isoformat(),
                g.get_difficulty_display(),
                g.get_question_type_display(),
                g.used_pages,
                g.pdf.file.name if g.pdf else "",
                (g.prompt or "").replace("\n", " ")[:200],
            ])
        return response

    gens = qs.order_by("-created_at")
    summary = {
        "total": qs.count(),
        "by_type": {
            "객관식": qs.filter(question_type="multiple_choice").count(),
            "서술형": qs.filter(question_type="short_answer").count(),
            "OX": qs.filter(question_type="ox").count(),
        },
    }
    return render(request, "quizzes/history.html", {"generations": gens, "summary": summary})


@login_required
def questions(request, generation_id: int):
    """문제만 보여주는 페이지"""
    generation = QuizGeneration.objects.select_related("pdf").prefetch_related("questions").get(id=generation_id, user=request.user)
    return render(request, "quizzes/questions.html", {"generation": generation})


@login_required
def submit_answers(request, generation_id: int):
    """답안 제출 처리"""
    if request.method != "POST":
        return redirect("quiz_questions", generation_id=generation_id)
    
    generation = QuizGeneration.objects.select_related("pdf").prefetch_related("questions").get(id=generation_id, user=request.user)
    questions = list(generation.questions.all())
    payload = []
    
    for q in questions:
        user_answer = request.POST.get(f"q_{q.id}", "").strip()
        print(f"문제 {q.id}: 사용자 답안 = '{user_answer}'")
        
        # 답안이 있거나 없어도 payload에 추가 (빈 답안도 허용)
        payload.append({
            "question": q.text,
            "user_answer": user_answer if user_answer else "답안을 작성하지 않았습니다.",
            "model_answer": q.model_answer,
            "keywords": q.keywords,
            "source_pages": q.source.split("p.")[-1] if "p." in q.source else "",
            "qtype": generation.question_type,
            "correct_index": q.correct_index,
        })
    
    if payload and len(payload) > 0:
        print(f"\n=== 답안 제출 디버깅 ===")
        print(f"제출된 답안 개수: {len(payload)}")
        print(f"문제 개수: {len(questions)}")
        
        # AI 채점 및 피드백 생성
        feedback_payload = grade_answers_and_feedback(payload)
        print(f"AI 채점 결과: {feedback_payload}")
        
        # UserAnswer 객체 생성
        graded_items = feedback_payload.get("graded", [])
        print(f"채점된 항목 개수: {len(graded_items)}")
        
        created_answers = 0
        for i, q in enumerate(questions):
            user_answer_text = request.POST.get(f"q_{q.id}", "").strip()
            print(f"문제 {i+1} (ID: {q.id}): 사용자 답안 = '{user_answer_text}'")
            
            # 답안이 없어도 UserAnswer 생성 (빈 답안도 허용)
            if i < len(graded_items):
                try:
                    UserAnswer.objects.create(
                        user=request.user,
                        question=q,
                        answer_text=user_answer_text if user_answer_text else "답안을 작성하지 않았습니다.",
                        is_correct=graded_items[i].get("is_correct", False),
                        feedback=graded_items[i].get("feedback", ""),
                    )
                    created_answers += 1
                    print(f"  -> UserAnswer 생성 성공")
                except Exception as e:
                    print(f"  -> UserAnswer 생성 실패: {e}")
            else:
                # 채점 결과가 없는 경우에도 기본 UserAnswer 생성
                try:
                    UserAnswer.objects.create(
                        user=request.user,
                        question=q,
                        answer_text=user_answer_text if user_answer_text else "답안을 작성하지 않았습니다.",
                        is_correct=False,
                        feedback="채점 결과를 생성할 수 없습니다.",
                    )
                    created_answers += 1
                    print(f"  -> 기본 UserAnswer 생성 성공")
                except Exception as e:
                    print(f"  -> 기본 UserAnswer 생성 실패: {e}")
        
        print(f"총 {created_answers}개의 UserAnswer 생성됨")
        
        # 전체 피드백과 약한 출처 업데이트
        generation.overall_feedback = feedback_payload.get("overall", "")
        generation.weak_sources = feedback_payload.get("weak_sources", "")
        generation.save()
        
        print(f"=== 디버깅 완료 ===\n")
        
        messages.success(request, "답안이 제출되었습니다.")
        return redirect("quiz_result", generation_id=generation.id)
    
    messages.error(request, "답안을 제출할 수 없습니다.")
    return redirect("quiz_questions", generation_id=generation_id)


@login_required
def result(request, generation_id: int):
    """결과 페이지 - 답안, 모범답안, 피드백 등 표시"""
    generation = QuizGeneration.objects.select_related("pdf").prefetch_related("questions").get(id=generation_id, user=request.user)
    
    # Question을 통해 UserAnswer 조회
    questions = generation.questions.all()
    user_answers = []
    for question in questions:
        answers = question.answers.filter(user=request.user)
        user_answers.extend(answers)
    
    # 디버깅 정보 추가
    print(f"\n=== 결과 페이지 디버깅 ===")
    print(f"Generation ID: {generation_id}")
    print(f"User: {request.user.username}")
    print(f"Questions 개수: {questions.count()}")
    print(f"UserAnswer 개수: {len(user_answers)}")
    for answer in user_answers:
        print(f"  - Question {answer.question.id}: '{answer.answer_text}' (정답: {answer.is_correct})")
    print(f"========================\n")
    
    return render(request, "quizzes/result.html", {"generation": generation, "user_answers": user_answers})


@login_required
def take_quiz(request, generation_id: int):
    generation = QuizGeneration.objects.prefetch_related("questions").get(id=generation_id, user=request.user)
    questions = list(generation.questions.all())
    if request.method == "POST":
        form = AnswerForm(request.POST, questions=questions)
        if form.is_valid():
            payload = []
            for q in questions:
                user_answer = form.cleaned_data.get(f"q_{q.id}")
                payload.append({
                    "question": q.text,
                    "user_answer": user_answer,
                    "model_answer": q.model_answer,
                    "keywords": q.keywords,
                    "source_pages": q.source.split("p.")[-1] if "p." in q.source else "",
                    "qtype": generation.question_type,
                    "correct_index": q.correct_index,
                })
            result = grade_answers_and_feedback(payload)
            graded = result.get("graded", [])
            for q, g in zip(questions, graded):
                generation.useranswer_set.create(
                    question=q,
                    user=request.user,
                    answer_text=payload[questions.index(q)]["user_answer"],
                    is_correct=bool(g.get("is_correct")),
                    feedback=g.get("feedback", ""),
                )
            generation.overall_feedback = result.get("overall", "")
            generation.weak_sources = result.get("weak_sources", "")
            generation.save(update_fields=["overall_feedback", "weak_sources"])
            return redirect("quiz_result", generation_id=generation.id)
    else:
        form = AnswerForm(questions=questions)
    return render(request, "quizzes/take_quiz.html", {"generation": generation, "form": form})

# Create your views here.
