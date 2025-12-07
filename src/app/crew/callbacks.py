from typing import Any, Callable, Union, List
from app.utils.logger import send_log_to_clients

def create_step_callback(agent_name: str) -> Callable:
    """
    Cria um callback personalizado que já "sabe" o nome do agente.
    """
    def callback(step_output: Union[Any, List[Any]]):
        clean_content = ""

        # Lógica de Parsing (O CrewAI pode retornar uma lista de ações ou um objeto de finalização)
        if isinstance(step_output, list):
            # Geralmente quando usa ferramentas, retorna uma lista de AgentAction
            actions = []
            for item in step_output:
                if hasattr(item, 'tool'):
                    actions.append(f"Usando ferramenta '{item.tool}' com input: {item.tool_input}")
                elif hasattr(item, 'log'):
                    actions.append(item.log)
            clean_content = "\n".join(actions)
        
        elif hasattr(step_output, 'output'):
            # AgentFinish (Resposta final do passo)
            clean_content = step_output.output
        
        else:
            # Fallback
            clean_content = str(step_output)

        # Enviamos o nome do agente junto com o conteúdo
        send_log_to_clients({
            "type": "step",
            "agent": agent_name, 
            "content": clean_content
        })

    return callback

def on_task_callback(output: Any):
    """Callback executado ao finalizar uma tarefa."""
    # Convertendo output para string de forma segura
    content_str = str(output)
    if hasattr(output, 'raw'):
        content_str = output.raw

    send_log_to_clients({
        "type": "task_finished", 
        "content": content_str
    })