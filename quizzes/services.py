from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any
from django.conf import settings
from openai import OpenAI


def get_openai_client() -> OpenAI | None:
    api_key = getattr(settings, "OPENAI_API_KEY", None)
    if not api_key:
        return None
    return OpenAI(api_key=api_key)


def generate_questions_from_context(context_text: str, difficulty: str, qtype: str, user_prompt: str, num_questions: int = 5) -> List[Dict[str, Any]]:
    client = get_openai_client()
    if not client:
        return [
            {"question": "컨텍스트의 핵심 주제를 요약하시오.", "model_answer": "요약...", "keywords": "요약", "source_pages": "1"}
        ]
    
    # 교육적이고 명확한 문제 생성 프롬프트
    system = """당신은 교육 전문가입니다. PDF 내용을 분석하여 고품질의 시험 문제를 생성합니다.

객관식 문제 생성 시 다음을 준수하세요:
- 문제는 핵심 개념을 정확히 평가해야 합니다
- 선택지는 모두 그럴듯하지만 정답은 명확해야 합니다
- 오답 선택지는 일반적인 오개념이나 관련된 다른 개념이어야 합니다
- 선택지의 길이와 형식을 일관성 있게 유지하세요
- "위의 모든 것", "아무것도 해당하지 않음" 같은 패턴을 피하세요

반드시 JSON 배열 형식으로만 응답하세요."""
    
    user = f"""다음 내용에서 {num_questions}개의 {qtype} 문제를 만들어주세요.

난이도: {difficulty}
사용자 요청: {user_prompt if user_prompt else '없음'}

응답 형식:
[
  {{
    "question": "문제 내용",
    "model_answer": "모범 답안",
    "keywords": "핵심 키워드",
    "source_pages": "페이지 번호",
    "choices": ["선택지1", "선택지2", "선택지3", "선택지4", "선택지5"],
    "correct_index": 0
  }}
]

객관식 문제 생성 가이드라인:
1. 문제는 명확하고 구체적으로 작성하세요
2. 정답은 1개만 존재해야 합니다
3. 오답 선택지는 그럴듯하지만 명확히 틀린 내용이어야 합니다
4. 선택지들은 비슷한 길이와 형식으로 작성하세요
5. "모든 것", "없음", "위의 모든 것" 같은 일반적인 오답 패턴을 피하세요
6. 각 선택지는 독립적으로 의미가 있어야 합니다
7. 정답의 인덱스는 0-4 중 하나로 설정하세요

문제 유형별 요구사항:
- 객관식: choices 배열에 정확히 5개의 선택지, correct_index는 0-4
- 주관식: choices는 빈 배열 [], correct_index는 0
- O/X: choices는 ["O", "X"], correct_index는 0 또는 1

내용:
{context_text[:3000]}"""
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        import json
        
        response_text = resp.choices[0].message.content.strip()
        print(f"\n=== AI 원본 응답 ===")
        print(response_text)
        print(f"==================\n")
        
        # JSON 배열 추출
        start_idx = response_text.find('[')
        end_idx = response_text.rfind(']') + 1
        
        if start_idx != -1 and end_idx > start_idx:
            json_text = response_text[start_idx:end_idx]
            print(f"=== 추출된 JSON ===")
            print(json_text)
            print(f"==================\n")
            
            try:
                questions = json.loads(json_text)
                print(f"JSON 파싱 성공! 문제 개수: {len(questions)}")
            except json.JSONDecodeError as e:
                print(f"JSON 파싱 실패: {e}")
                raise ValueError("JSON 형식이 올바르지 않습니다")
        else:
            print("JSON 배열을 찾을 수 없습니다. 전체 응답을 파싱 시도...")
            questions = json.loads(response_text)
        
        # 응답 검증
        if not isinstance(questions, list):
            print(f"응답이 배열이 아닙니다. 타입: {type(questions)}")
            raise ValueError("응답이 배열이 아닙니다")
        
        if len(questions) == 0:
            print("빈 배열입니다")
            raise ValueError("빈 배열입니다")
        
        # 각 문제 검증 및 정리
        valid_questions = []
        for i, q in enumerate(questions):
            if isinstance(q, dict) and 'question' in q:
                valid_questions.append({
                    "question": q.get("question", f"문제 {i+1}"),
                    "model_answer": q.get("model_answer", "답안을 작성해주세요"),
                    "keywords": q.get("keywords", "핵심 키워드"),
                    "source_pages": q.get("source_pages", "1"),
                    "choices": q.get("choices", []),
                    "correct_index": q.get("correct_index", 0)
                })
                print(f"문제 {i+1}: {q.get('question', '')[:50]}...")
        
        if not valid_questions:
            print("유효한 문제가 없습니다")
            raise ValueError("유효한 문제가 없습니다")
        
        # 요청한 개수만큼 조정
        if len(valid_questions) > num_questions:
            valid_questions = valid_questions[:num_questions]
            print(f"문제 개수를 {num_questions}개로 제한했습니다")
        
        # 부족한 경우 기본 문제 추가
        while len(valid_questions) < num_questions:
            valid_questions.append({
                "question": f"PDF 내용에 대한 문제 {len(valid_questions) + 1}",
                "model_answer": "답안을 작성해주세요",
                "keywords": "핵심 키워드",
                "source_pages": "1",
                "choices": [],
                "correct_index": 0
            })
            print(f"기본 문제 {len(valid_questions)} 추가")
        
        print(f"최종 문제 개수: {len(valid_questions)}")
        return valid_questions
        
    except Exception as e:
        print(f"\n=== 에러 발생 ===")
        print(f"에러: {e}")
        if 'resp' in locals():
            print(f"AI 응답: {resp.choices[0].message.content}")
        print(f"===============\n")
        
        # 기본 문제 생성
        print("기본 문제를 생성합니다...")
        return [
            {
                "question": f"PDF 내용에 대한 문제 {i+1}",
                "model_answer": "답안을 작성해주세요",
                "keywords": "핵심 키워드",
                "source_pages": "1",
                "choices": [],
                "correct_index": 0
            }
            for i in range(num_questions)
        ]


def grade_answers_and_feedback(items: List[Dict[str, str]]) -> Dict[str, Any]:
    client = get_openai_client()
    if not client:
        # naive grading fallback
        graded = []
        wrong_pages: List[str] = []
        for it in items:
            model_ans = (it.get("model_answer") or "").strip()
            user_ans = (it.get("user_answer") or "").strip()
            qtype = it.get("qtype") or ""
            if qtype == "ox":
                def norm_ox(s: str) -> str:
                    s = s.strip().upper()
                    if s in {"O", "X"}:
                        return s
                    if s.startswith("O"):
                        return "O"
                    if s.startswith("X"):
                        return "X"
                    if "TRUE" in s:
                        return "O"
                    if "FALSE" in s:
                        return "X"
                    return ""
                correct = norm_ox(model_ans) and (norm_ox(model_ans) == norm_ox(user_ans))
            elif qtype == "multiple_choice":
                # Expect user_answer to be index as str, compare to correct_index
                try:
                    correct_idx = int((it.get("correct_index") or -1))
                    user_idx = int((user_ans or -999))
                except Exception:
                    correct_idx, user_idx = -1, -2
                correct = correct_idx >= 0 and (correct_idx == user_idx)
            else:
                correct = model_ans and (model_ans in user_ans)
            if not user_ans:
                graded.append({"is_correct": False, "feedback": "답안을 작성하지 않으셨네요. 다음에는 모르는 부분이라도 생각나는 키워드라도 적어보세요!"})
            elif correct:
                graded.append({"is_correct": True, "feedback": "정확한 답안입니다! 잘하셨어요."})
            else:
                graded.append({"is_correct": False, "feedback": "틀렸지만 시도해보신 점이 좋습니다. 모범답안을 참고해서 다시 학습해보세요."})
            if not correct:
                wrong_pages.extend(str(p).strip() for p in it.get("source_pages", "").split(",") if p)
        overall = "수고하셨습니다! 틀린 문제가 있어도 걱정하지 마세요. 모범답안을 참고해서 다시 학습하시면 더 좋은 결과를 얻을 수 있을 거예요. 꾸준한 학습이 중요합니다!"
        return {"graded": graded, "overall": overall, "weak_sources": ",".join(sorted(set(wrong_pages)))}

    system = "제공된 답안을 모범답안/키워드를 기준으로 관대하게 채점하고 건설적인 피드백을 제공하세요. 답안이 비어있거나 부정확해도 격려하는 피드백을 주세요."
    user = (
        "입력: JSON 배열 [{question, user_answer, model_answer, keywords, source_pages}]\n"
        "출력: {graded: [{is_correct, feedback}], overall: string, weak_sources: comma-pages}\n\n"
        "채점 기준:\n"
        "- 답안이 비어있으면 '답안을 작성하지 않았습니다'라고 표시\n"
        "- 키워드가 일부 포함되어 있으면 부분 점수 인정\n"
        "- 완전히 틀렸어도 격려하는 피드백 제공\n"
        "- 학습에 도움이 되는 구체적인 조언 포함" 
    )
    try:
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user + "\n데이터:" + str(items)}
            ],
            temperature=0.3
        )
        import json
        
        response_text = resp.choices[0].message.content.strip()
        print(f"\n=== AI 채점 응답 ===")
        print(response_text)
        print(f"==================\n")
        
        # JSON 파싱 시도
        try:
            result = json.loads(response_text)
            print(f"AI 채점 파싱 성공: {result}")
            return result
        except json.JSONDecodeError as e:
            print(f"AI 채점 JSON 파싱 실패: {e}")
            # 기본 채점 결과 생성
            graded = []
            for i, item in enumerate(items):
                user_ans = item.get("user_answer", "").strip()
                if not user_ans:
                    graded.append({
                        "is_correct": False,
                        "feedback": "답안을 작성하지 않으셨네요. 다음에는 모르는 부분이라도 생각나는 키워드라도 적어보세요!"
                    })
                else:
                    graded.append({
                        "is_correct": False,
                        "feedback": "답안을 제출해주셔서 감사합니다! 모범답안을 참고해서 다시 학습해보세요."
                    })
            return {
                "graded": graded,
                "overall": "수고하셨습니다! AI 채점에 문제가 있었지만, 답안을 제출해주신 점이 좋습니다. 모범답안을 참고해서 학습해보세요.",
                "weak_sources": ""
            }
            
    except Exception as e:
        print(f"Error grading answers: {e}")
        # 기본 채점 결과 생성
        graded = []
        for i, item in enumerate(items):
            user_ans = item.get("user_answer", "").strip()
            if not user_ans:
                graded.append({
                    "is_correct": False,
                    "feedback": "답안을 작성하지 않으셨네요. 다음에는 모르는 부분이라도 생각나는 키워드라도 적어보세요!"
                })
            else:
                graded.append({
                    "is_correct": False,
                    "feedback": "답안을 제출해주셔서 감사합니다! 모범답안을 참고해서 다시 학습해보세요."
                })
        return {
            "graded": graded,
            "overall": "수고하셨습니다! 채점 중 오류가 있었지만, 답안을 제출해주신 점이 좋습니다. 모범답안을 참고해서 학습해보세요.",
            "weak_sources": ""
        }

