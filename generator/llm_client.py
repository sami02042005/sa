"""Client minimal et interchangeable pour Gemini, Mistral, Groq, OpenAI ou mock."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

try:  # Le mode mock reste utilisable même avant l'installation des dépendances optionnelles.
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - chemin sans python-dotenv
    pass


_PROVIDER_CONFIG = {
    "openai": ("OPENAI_API_KEY", "https://api.openai.com/v1/chat/completions", "gpt-4o-mini"),
    "groq": ("GROQ_API_KEY", "https://api.groq.com/openai/v1/chat/completions", "llama-3.3-70b-versatile"),
    "mistral": ("MISTRAL_API_KEY", "https://api.mistral.ai/v1/chat/completions", "mistral-small-latest"),
    "gemini": ("GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/models", "gemini-2.0-flash"),
}


@dataclass(frozen=True)
class LLMConfig:
    provider: str
    model: str
    timeout: int = 60

    @classmethod
    def from_env(cls) -> "LLMConfig":
        provider = os.getenv("LLM_PROVIDER", "mock").strip().lower()
        if provider not in {"mock", *_PROVIDER_CONFIG}:
            raise ValueError(f"LLM_PROVIDER non pris en charge: {provider}")
        default_model = _PROVIDER_CONFIG.get(provider, ("", "", "mock-v1"))[2]
        return cls(
            provider=provider,
            model=os.getenv("LLM_MODEL", default_model).strip() or default_model,
            timeout=int(os.getenv("LLM_TIMEOUT_SECONDS", "60")),
        )


class LLMClient:
    """Exécute une complétion JSON sans exposer ni journaliser les secrets."""

    def __init__(self, config: LLMConfig | None = None):
        self.config = config or LLMConfig.from_env()

    def generate(self, prompt: str, *, mock_story: dict[str, Any] | None = None) -> str:
        if self.config.provider == "mock":
            if mock_story is None:
                raise ValueError("Le mode mock attend le contexte de la User Story.")
            from generator.mock_data import cases_for_story

            return json.dumps(cases_for_story(mock_story), ensure_ascii=False, indent=2)
        if self.config.provider == "gemini":
            return self._generate_gemini(prompt)
        return self._generate_openai_compatible(prompt)

    def _api_key(self) -> str:
        env_name = _PROVIDER_CONFIG[self.config.provider][0]
        api_key = os.getenv(env_name, "").strip()
        if not api_key:
            raise RuntimeError(
                f"Le fournisseur {self.config.provider} est sélectionné, mais {env_name} n'est pas défini. "
                "Configurez-le dans .env; ne placez jamais la clé dans le dépôt."
            )
        return api_key

    def _post_json(self, url: str, payload: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", **headers},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.config.timeout) as response:
                return json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            # Ne jamais afficher l'URL avec query key (Gemini) ni le corps de la requête.
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"Erreur HTTP du fournisseur LLM ({exc.code}): {detail}") from exc
        except URLError as exc:
            raise RuntimeError(f"Fournisseur LLM inaccessible: {exc.reason}") from exc
        except TimeoutError as exc:
            raise RuntimeError("Délai dépassé lors de l'appel au fournisseur LLM.") from exc

    def _generate_openai_compatible(self, prompt: str) -> str:
        api_key = self._api_key()
        _, url, _ = _PROVIDER_CONFIG[self.config.provider]
        payload = {
            "model": self.config.model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "Tu es un ingénieur QA ISTQB. Réponds au format JSON demandé uniquement."},
                {"role": "user", "content": prompt},
            ],
        }
        data = self._post_json(url, payload, {"Authorization": f"Bearer {api_key}"})
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Réponse LLM OpenAI-compatible inattendue.") from exc

    def _generate_gemini(self, prompt: str) -> str:
        api_key = self._api_key()
        base_url = _PROVIDER_CONFIG["gemini"][1]
        url = f"{base_url}/{quote(self.config.model, safe='')}:generateContent?key={quote(api_key, safe='')}"
        payload = {
            "systemInstruction": {
                "parts": [{"text": "Tu es un ingénieur QA ISTQB. Réponds au format JSON demandé uniquement."}]
            },
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
        }
        data = self._post_json(url, payload, {})
        try:
            return "".join(part["text"] for part in data["candidates"][0]["content"]["parts"])
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Réponse Gemini inattendue.") from exc
