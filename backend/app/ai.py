import os
import json
import requests


def summarize_with_ollama(company_name: str, observations: list[dict]) -> str:
    base = os.getenv(
        "OLLAMA_BASE_URL",
        "http://ollama:11434"
    ).rstrip("/")

    model = os.getenv("OLLAMA_MODEL", "gemma4:latest")

    prompt = f"""
Du er SENTINEL, en analytisk assistent til cybersikkerhed og pentest lead intelligence.

Analyser følgende virksomhed ud fra de leverede offentligt observerede signaler.

Virksomhed: {company_name}

Observationer:
{json.dumps(observations, ensure_ascii=False, indent=2)}

Krav:
1. Skeln tydeligt mellem observerede fakta og hypoteser.
2. Opfind ikke teknologier, sikkerhedsproblemer eller forhold, der ikke fremgår af observationerne.
3. Forklar hvilke pentest-ydelser der eventuelt kan være relevante.
4. Beskriv datagrundlagets begrænsninger.
5. Fravær af oplysninger må ikke tolkes som fravær af sikkerhedsforanstaltninger.
6. Skriv på dansk.

Returnér en kort, struktureret analyse.
"""

    try:
        response = requests.post(
            f"{base}/api/generate",
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
            },
            timeout=180,
        )
        response.raise_for_status()
        return response.json().get("response", "")

    except requests.RequestException as exc:
        return f"Ollama connection error: {exc}"
