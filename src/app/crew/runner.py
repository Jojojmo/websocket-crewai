from crewai import Agent, Task, Crew, Process
from app.utils.logger import send_log_to_clients
# Importamos a nova factory
from app.crew.callbacks import create_step_callback, on_task_callback 
from app.crew.guardrails import create_guardrail_for_task

def run_crew_execution(topic: str):
    send_log_to_clients({"type": "system", "content": f"Iniciando workflow para: {topic}"})

    # Nome do agente definido em variável para garantir consistência
    agent_name = 'Social Media Writer'

    writer = Agent(
        role=agent_name,
        goal='Criar posts curtos e virais.',
        backstory='Você escreve posts diretos e engajadores.',
        verbose=True,
        step_callback=create_step_callback(agent_name)
    )

    tweet_guardrail = create_guardrail_for_task("Validação do Tweet")

    task = Task(
        description=f"Escrever um tweet sobre {topic}.",
        expected_output='Um texto de tweet pronto para publicar.',
        agent=writer,
        callback=on_task_callback,
        guardrail=tweet_guardrail
    )

    crew = Crew(
        agents=[writer],
        tasks=[task],
        process=Process.sequential,
        verbose=True
    )

    try:
        result = crew.kickoff()
        send_log_to_clients({"type": "final", "content": str(result)})
    except Exception as e:
        send_log_to_clients({"type": "system", "content": f"Erro fatal: {str(e)}"})