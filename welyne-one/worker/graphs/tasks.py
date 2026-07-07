"""
Tâches Celery. Phase 0 : une tâche hello-world qui valide toute la chaîne
(worker -> passerelle LLM -> Groq -> Langfuse), conformément à la porte de
démo de la spec §8 Phase 0 : "un appel LLM tracé visible dans Langfuse".
"""
from celery_app import celery_app
from llm_gateway.gateway import LLMGateway, TaskProfile


@celery_app.task(name="tasks.hello_world_llm_call")
def hello_world_llm_call(prompt: str = "Réponds uniquement par 'Welyne One est en ligne.'") -> dict:
    gateway = LLMGateway()
    response = gateway.complete(
        system="Tu es un assistant de test de démarrage.",
        user=prompt,
        profile=TaskProfile.EXTRACT,
    )
    return {
        "content": response.content,
        "model": response.model,
        "provider": response.provider,
        "latency_ms": response.latency_ms,
    }
