import json
import re
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from anthropic import Anthropic

app = FastAPI(title="French Trainer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Anthropic()


def clean_json(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


class AnalyzeRequest(BaseModel):
    transcription: str
    exercise_context: str = ""
    user_level: str = "A1"
    previous_errors: list[str] = []


class ExerciseRequest(BaseModel):
    user_level: str = "A1"
    previous_errors: list[str] = []
    day_number: int = 1


ANALYZE_SYSTEM = """Você é um coach de francês especialista em ajudar falantes de português e espanhol a atingirem fluência natural no francês falado.

Analise o francês transcrito com atenção a:
- Erros gramaticais (conjugação, concordância, artigos, preposições)
- Estrutura de frases (ordem das palavras)
- Vocabulário (escolhas naturais vs. calques do português)
- Aspectos de pronúncia inferidos do texto

Seja encorajador mas preciso. Mostre padrões, não apenas certo/errado. Compare com português/espanhol quando útil."""

EXERCISE_SYSTEM = """Você é um coach de conversação em francês criando exercícios diários progressivos para falantes de português/espanhol que querem fluência rápida.

Crie exercícios práticos, conversacionais e baseados em situações reais. Foque no francês falado e cotidiano."""


@app.post("/api/analyze")
async def analyze_speech(request: AnalyzeRequest):
    errors_ctx = ""
    if request.previous_errors:
        errors_ctx = f"\nErros recorrentes do usuário para prestar atenção: {', '.join(request.previous_errors[:6])}"

    exercise_ctx = ""
    if request.exercise_context:
        exercise_ctx = f"\nContexto do exercício: {request.exercise_context}"

    prompt = f"""Analise este texto em francês de um falante de português/espanhol (nível {request.user_level}):

Texto transcrito: "{request.transcription}"{exercise_ctx}{errors_ctx}

Retorne APENAS JSON válido com esta estrutura exata (sem markdown):
{{
  "corrected_text": "versão completamente corrigida e natural",
  "html_correction": "frase completa com erros marcados inline. Use <del class='error'>parte errada</del><ins class='fix'> parte correta</ins>. Partes corretas ficam como texto simples.",
  "error_annotations": [
    {{
      "wrong": "exatamente o que foi dito de errado",
      "correct": "como deveria ser",
      "explanation": "por que (máx 1 frase clara, em português)",
      "type": "grammar|vocabulary|structure|word_order"
    }}
  ],
  "scores": {{
    "grammar": <inteiro 0-10>,
    "pronunciation_estimate": <inteiro 0-10 baseado na complexidade tentada e desafios típicos do nível>,
    "comprehension": <inteiro 0-10, quanto um nativo entenderia facilmente>
  }},
  "score_explanations": {{
    "grammar": "uma linha sobre a nota de gramática",
    "pronunciation_estimate": "sons-chave para trabalhar (ex: nasais, u, r)",
    "comprehension": "uma linha sobre clareza para um nativo"
  }},
  "patterns": ["padrão gramatical importante 1", "padrão importante 2"],
  "encouragement": "1 frase encorajadora e específica",
  "next_focus": "Uma coisa concreta para praticar na próxima sessão"
}}"""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2000,
            system=ANALYZE_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return json.loads(clean_json(message.content[0].text))
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar resposta da IA: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/exercise")
async def get_exercise(request: ExerciseRequest):
    errors_ctx = ""
    if request.previous_errors:
        errors_ctx = f"\nErros frequentes do usuário para revisar nesta sessão: {', '.join(request.previous_errors[:5])}"

    prompt = f"""Crie o exercício diário de francês para nível {request.user_level} (sessão número {request.day_number}).{errors_ctx}

Retorne APENAS JSON válido (sem markdown):
{{
  "day": {request.day_number},
  "theme": "tema de hoje em francês",
  "theme_pt": "tema em português",
  "explanation": "Explicação do ponto gramatical ou vocabulário em foco hoje. Máx 5 linhas. Em português com exemplos em francês destacados.",
  "grammar_focus": "nome do ponto gramatical principal",
  "portuguese_tip": "Como isso difere do ou se parece com o português — comparação útil",
  "warm_up": {{
    "instruction": "instrução simples para o aquecimento",
    "items": ["tarefa de repetição ou tradução 1", "tarefa 2", "tarefa 3"]
  }},
  "exercises": [
    {{
      "number": 1,
      "type": "translate|complete|transform|free_speech",
      "instruction": "o que o usuário deve fazer (em português)",
      "prompt": "a tarefa real em francês ou português",
      "hint": "dica opcional",
      "model_answer": "resposta modelo (vazio para free_speech)"
    }},
    {{
      "number": 2,
      "type": "translate|complete|transform|free_speech",
      "instruction": "instrução",
      "prompt": "tarefa",
      "hint": "",
      "model_answer": "resposta"
    }},
    {{
      "number": 3,
      "type": "free_speech",
      "instruction": "Responda livremente em francês",
      "prompt": "situação cotidiana real para discutir",
      "hint": "palavras úteis: ...",
      "model_answer": ""
    }}
  ],
  "free_speech_prompt": "Descreva ou simule uma situação real da vida cotidiana para praticar em francês (1-2 frases de contexto em português)",
  "vocabulary": [
    {{"word": "le mot", "ipa": "[mɔ]", "pt": "a palavra", "example": "J'apprends un nouveau mot."}}
  ]
}}

Crie exercícios progressivamente mais difíceis dentro da sessão. Foque 100% em situações reais de conversação."""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=2500,
            system=EXERCISE_SYSTEM,
            messages=[{"role": "user", "content": prompt}],
        )
        return json.loads(clean_json(message.content[0].text))
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Erro ao processar exercício: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


frontend_path = Path(__file__).parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")
