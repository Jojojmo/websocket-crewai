from typing import Tuple, Any, Callable
from pydantic import BaseModel, Field, ValidationError
from app.utils.logger import send_log_to_clients

# --- Modelo Pydantic ---
class TweetValidationModel(BaseModel):
    content: str = Field(..., min_length=10, max_length=280)

    def check_business_rules(self):
        if "#" not in self.content:
            raise ValueError("O tweet deve conter pelo menos uma hashtag (#).")
        if "erro" in self.content.lower():
            raise ValueError("O tweet não pode conter a palavra 'erro'.")
        return True

# --- Factory do Guardrail ---
def create_guardrail_for_task(task_context_description: str, len_content=50) -> Callable:
    """
    Retorna uma função validadora com contexto injetado para logs precisos.
    """
    def validator(result: Any) -> Tuple[bool, Any]:
        # Extração segura do conteúdo (trata TaskOutput vs string)
        real_content = ""
        if hasattr(result, 'raw'):
            real_content = result.raw
        else:
            real_content = str(result)

        # Log inicial
        send_log_to_clients({
            "type": "guardrail_check",
            "task": task_context_description,
            "content": f"Analisando: {real_content[:len_content]}..."
        })

        try:
            # Validação
            model = TweetValidationModel(content=real_content)
            model.check_business_rules()

            # Sucesso
            send_log_to_clients({
                "type": "guardrail_success",
                "task": task_context_description,
                "content": "Validação Aprovada! Regras de negócio atendidas."
            })
            return (True, result)

        except (ValidationError, ValueError) as e:
            # Falha
            error_msg = str(e)
            send_log_to_clients({
                "type": "guardrail_fail",
                "task": task_context_description,
                "content": f"Reprovado: {error_msg}. Solicitando correção..."
            })
            return (False, f"Erro de validação: {error_msg}. Corrija e tente novamente.")

    return validator