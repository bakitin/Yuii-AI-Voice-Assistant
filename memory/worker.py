class Memory:

    def __init__(self):
        self.memory = {
            "identity": None,
            "technical_preferences": None,
            "knowledge": None,
            "goals": None,
            "operational_context": None,
        }

    def passes_gatekeeper(self, text: str) -> bool:
        normalized_text = text.lower()

        temporal_keywords = [
            "hoy",
            "ahora",
            "estoy triste",
            "estoy feliz",
            "me siento",
            "deprimido",
            "suicidio",
        ]
        if any(keyword in normalized_text for keyword in temporal_keywords):
            return False

        if len(normalized_text.split()) < 4:
            return False

        return True

    def classify_category(self, text: str) -> str | None:
        normalized_text = text.lower()

        if any(keyword in normalized_text for keyword in ["soy", "me dedico", "mi rol"]):
            return "identity"

        if any(keyword in normalized_text for keyword in ["prefiero", "no me gusta", "quiero que", "me gustaria", "quisiera", "me disgusta"]):
            return "technical_preferences"

        if any(keyword in normalized_text for keyword in ["no entiendo", "estoy aprendiendo", "ya sé"]):
            return "knowledge"

        if any(keyword in normalized_text for keyword in ["quiero", "mi objetivo", "estoy construyendo", "quisiera"]):
            return "goals"

        if any(keyword in normalized_text for keyword in ["uso", "trabajo con", "mi stack", "postgres", "windows"]):
            return "operational_context"

        return None

    def decide_action(self, category: str, text: str, memory_store: dict) -> str:
        current_value = memory_store.get(category)

        if current_value is None:
            return "SAVE_NEW"

        if text != current_value:
            return "UPDATE_EXISTING"

        return "DISCARD"

    def memory_filter(self, text: str, memory_store: dict):
        if not self.passes_gatekeeper(text):
            return "DISCARD", None

        category = self.classify_category(text)
        if category is None:
            return "DISCARD", None

        action = self.decide_action(category, text, memory_store)
        return action, category

    # Backward-compatible aliases for previous Spanish API.
    def pasa_gatekeeper(self, texto: str) -> bool:
        return self.passes_gatekeeper(texto)

    def clasificar_categoria(self, texto: str) -> str | None:
        return self.classify_category(texto)

    def decidir_accion(self, categoria: str, texto: str, memoria: dict) -> str:
        return self.decide_action(categoria, texto, memoria)

    def filtro_memoria(self, texto: str, memoria: dict):
        return self.memory_filter(texto, memoria)

