"""Rule-based English-to-Spanish travel and tourism translator."""

import csv
import re
from pathlib import Path


class TravelTranslator:

    def __init__(self, dataset_file=None):
        if dataset_file is None:
            dataset_file = Path(__file__).with_name("travel_dataset.csv")

        self.dataset_file = Path(dataset_file)
        self.data = self._load_dataset(self.dataset_file)

        self.dataset_lookup = {
            self.clean_text(row["english"]): row["spanish"]
            for row in self.data
        }

        # Common travel locations.
        self.places = {
            "airport": "el aeropuerto",
            "check in counter": "el mostrador de facturación",
            "check-in counter": "el mostrador de facturación",
            "baggage claim": "la zona de recogida de equipaje",
            "departure gate": "la puerta de embarque",
            "security check": "el control de seguridad",
            "hotel": "el hotel",
            "museum": "el museo",
            "restaurant": "el restaurante",
            "hospital": "el hospital",
            "pharmacy": "la farmacia",
            "beach": "la playa",
            "park": "el parque",
            "city center": "el centro de la ciudad",
            "city centre": "el centro de la ciudad",
            "train station": "la estación de tren",
            "bus station": "la estación de autobuses",
            "bus stop": "la parada de autobús",
            "toilet": "el baño",
            "restroom": "el baño",
            "bathroom": "el baño",
            "ticket office": "la taquilla",
            "tourist information office":
                "la oficina de información turística",
            "tourist information center":
                "el centro de información turística",
            "zoo": "el zoológico",
            "shopping mall": "el centro comercial",
            "police station": "la comisaría",
            "bank": "el banco",
            "atm": "el cajero automático",
            "supermarket": "el supermercado",
            "supermarket": "el supermercado",
            "market": "el mercado",
            "bank": "el banco",
            "police station": "la comisaría",
            "post office": "la oficina de correos",
            "shopping mall": "el centro comercial",
            "clinic": "la clínica",
            "toilet": "el baño",
            "restroom": "el baño",
            "hotel room": "la habitación del hotel",
            "car rental": "el alquiler de coches",
            "car park": "el aparcamiento",
            "subway station": "la estación de metro",
            "bus stop": "la parada de autobús",
            "ticket office": "la taquilla",
        }

        # Common destinations.
        self.destinations = {
            "madrid": "Madrid",
            "paris": "París",
            "london": "Londres",
            "rome": "Roma",
            "barcelona": "Barcelona",
            "new york": "Nueva York",
            "tokyo": "Tokio",
            "dubai": "Dubái",
            "singapore": "Singapur",
            "mexico city": "Ciudad de México",
            "seville": "Sevilla",
            "valencia": "Valencia",
            "granada": "Granada",
            "lisbon": "Lisboa",
            "berlin": "Berlín",
            "spain": "España",
            "france": "Francia",
            "italy": "Italia",
            "japan": "Japón",
            "canada": "Canadá",
            "australia": "Australia",
            "brazil": "Brasil",
        }

        self.vocabulary = {
            # Food and restaurants
            "food": "comida",
            "breakfast": "desayuno",
            "lunch": "almuerzo",
            "dinner": "cena",
            "water": "agua",
            "bill": "cuenta",
            "menu": "menú",

            # Accommodation
            "room": "habitación",
            "reservation": "reserva",
            "key": "llave",
            "luggage": "equipaje",

            # Transport
            "bus": "autobús",
            "train": "tren",
            "taxi": "taxi",
            "ticket": "billete",
            "platform": "andén",

            # Shopping and money
            "money": "dinero",
            "price": "precio",
            "shop": "tienda",
            "market": "mercado",

            # Communication and emergencies
            "phone": "teléfono",
            "charger": "cargador",
            "medicine": "medicina",
            "doctor": "médico",
            "police": "policía",
            "help": "ayuda",
            "passport": "pasaporte",
        }

        self.number_words = {
            1: "uno", 2: "dos", 3: "tres", 4: "cuatro",
            5: "cinco", 6: "seis", 7: "siete", 8: "ocho",
            9: "nueve", 10: "diez", 11: "once", 12: "doce",
            13: "trece", 14: "catorce", 15: "quince",
            16: "dieciséis", 17: "diecisiete",
            18: "dieciocho", 19: "diecinueve", 20: "veinte",
        }

    @staticmethod
    def _load_dataset(path):
        """Load and validate the bilingual CSV dataset."""
        path = Path(path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Dataset not found: {path}. "
                "Keep travel_dataset.csv beside translator.py."
            )

        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            required = {"category", "english", "spanish"}

            if not reader.fieldnames or not required.issubset(
                reader.fieldnames
            ):
                raise ValueError(
                    "CSV must contain category, english, and spanish columns."
                )

            rows = []

            for line_number, row in enumerate(reader, start=2):
                english = (row.get("english") or "").strip()
                spanish = (row.get("spanish") or "").strip()

                if not english or not spanish:
                    raise ValueError(
                        f"Missing English or Spanish text "
                        f"on CSV line {line_number}."
                    )

                rows.append({
                    "category": (row.get("category") or "").strip(),
                    "english": english,
                    "spanish": spanish,
                })

        return rows

    @staticmethod
    def tokenize(text):
        """Normalize English text while preserving contractions."""
        return re.findall(r"[a-z]+(?:'[a-z]+)?|\d+", text.lower())

    @classmethod
    def clean_text(cls, text):
        """Ignore capitalization, punctuation, and extra spaces."""
        return " ".join(cls.tokenize(text))

    @staticmethod
    def _strip_optional_the(text):
        text = text.strip()

        if text.startswith("the "):
            text = text[4:]

        return text

    def _get_place(self, place):
        """Find a known place after normalizing its name."""
        place = self._strip_optional_the(place.strip())
        place = re.sub(r"\s+", " ", place)
        return self.places.get(place)

    @staticmethod
    def _destination_phrase(spanish_place):
        """Build a destination phrase with the appropriate article."""
        if spanish_place.startswith("el "):
            return "al " + spanish_place[3:]

        if spanish_place.startswith("la "):
            return "a la " + spanish_place[3:]

        return "a " + spanish_place

    def _translate_place_question(self, sentence):
        patterns = (
            (r"where is (?:the )?(.+)", "where"),
            (r"where can i find (?:the )?(.+)", "find"),
            (r"where can i locate (?:the )?(.+)", "where"),
            (r"where can i get to (?:the )?(.+)", "where"),
            (r"where can i get (?:to )?(?:the )?(.+)", "where"),
        )

        for pattern, kind in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            spanish_place = self._get_place(match.group(1))

            if not spanish_place:
                return None

            if kind == "find":
                return f"¿Dónde puedo encontrar {spanish_place}?"

            return f"¿Dónde está {spanish_place}?"

        return None

    def _translate_indirect_place_question(self, sentence):
        patterns = (
            r"can you tell me where (?:the )?(.+?) is",
            r"could you tell me where (?:the )?(.+?) is",
            r"can you tell me how to find (?:the )?(.+)",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            place = match.group(1).strip()

            if pattern.endswith("is"):
                spanish_place = self._get_place(place)

                if spanish_place:
                    if pattern.startswith("could"):
                        return (
                            f"¿Podría decirme dónde está "
                            f"{spanish_place}?"
                        )

                    return f"¿Puede decirme dónde está {spanish_place}?"

            else:
                spanish_place = self._get_place(place)

                if spanish_place:
                    return (
                        f"¿Puede decirme cómo encontrar "
                        f"{spanish_place}?"
                    )

        return None

    def _translate_directions(self, sentence):
        patterns = (
            r"how can i get to (?:the )?(.+)",
            r"how do i get to (?:the )?(.+)",
            r"how do i reach (?:the )?(.+)",
            r"how can i reach (?:the )?(.+)",
            r"what is the way to (?:the )?(.+)",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            spanish_place = self._get_place(match.group(1))

            if not spanish_place:
                return None

            destination = self._destination_phrase(spanish_place)
            return f"¿Cómo puedo llegar {destination}?"

        return None

    def _translate_go_to_place(self, sentence):
        patterns = (
            (r"i need to go to (?:the )?(.+)", "Necesito ir"),
            (r"i want to go to (?:the )?(.+)", "Quiero ir"),
            (
                r"i would like to go to (?:the )?(.+)",
                "Me gustaría ir",
            ),
            (r"i have to go to (?:the )?(.+)", "Tengo que ir"),
            (r"please take me to (?:the )?(.+)", "Por favor, lléveme"),
        )

        for pattern, prefix in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            spanish_place = self._get_place(match.group(1))

            if not spanish_place:
                return None

            destination = self._destination_phrase(spanish_place)
            return f"{prefix} {destination}."

        return None

    def _translate_room_request(self, sentence):
        simple_patterns = (
            (r"i need a hotel room", "Necesito una habitación de hotel."),
            (r"i need a room", "Necesito una habitación."),
            (r"i want a hotel room", "Quiero una habitación de hotel."),
            (r"i want a room", "Quiero una habitación."),
            (
                r"i want to book a room",
                "Quiero reservar una habitación.",
            ),
            (
                r"i would like a hotel room",
                "Me gustaría una habitación de hotel.",
            ),
        )

        for pattern, translation in simple_patterns:
            if re.fullmatch(pattern, sentence):
                return translation

        night_patterns = (
            r"i need a room for (\d+) nights?",
            r"i want a room for (\d+) nights?",
            r"i would like a room for (\d+) nights?",
            r"book a room for (\d+) nights?",
        )

        for pattern in night_patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            count = int(match.group(1))

            if count not in self.number_words:
                return None

            if count == 1:
                quantity = "una noche"
            else:
                quantity = f"{self.number_words[count]} noches"

            return f"Necesito una habitación para {quantity}."

        return None

    def _translate_ticket_request(self, sentence):
        patterns = (
            (
                r"i want a ticket to (.+)",
                "Quiero un billete a",
            ),
            (
                r"i need a ticket to (.+)",
                "Necesito un billete a",
            ),
            (
                r"i would like a ticket to (.+)",
                "Me gustaría un billete a",
            ),
            (
                r"book a ticket to (.+)",
                "Reserve un billete a",
            ),
        )

        for pattern, prefix in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            destination = self.destinations.get(
                match.group(1).strip()
            )

            if not destination:
                return None

            return f"{prefix} {destination}."

        return None

    def _translate_travel_to_destination(self, sentence):
        patterns = (
            (r"i want to fly to (.+)", "Quiero volar a"),
            (r"i want to travel to (.+)", "Quiero viajar a"),
            (r"i want to go to (.+)", "Quiero ir a"),
            (
                r"i would like to visit (.+)",
                "Me gustaría visitar",
            ),
        )

        for pattern, prefix in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            destination = self.destinations.get(
                match.group(1).strip()
            )

            if not destination:
                return None

            return f"{prefix} {destination}."

        return None

    def _translate_water_request(self, sentence):
        patterns = (
            r"can i have a glass of water please",
            r"can you give me some water",
            r"can you give me water",
            r"can you give me some water please",
            r"can you give me water please",
            r"could you give me some water",
            r"could you give me water",
            r"could you please bring me water",
            r"could you please bring me some water",
            r"could you bring me water",
            r"could you bring me some water",
            r"could you bring me the water",
            
            r"could you please bring a glass of water",
            r"could you bring a glass of water",

        )

        for pattern in patterns:
            if re.fullmatch(pattern, sentence):
                return "¿Me puede traer agua, por favor?"

        return None

    def _translate_help_request(self, sentence):
        simple_patterns = (
            (
                r"could you please help me",
                "¿Podría ayudarme, por favor?",
            ),
            (
                r"could you help me",
                "¿Podría ayudarme?",
            ),
            (
                r"can you help me",
                "¿Puede ayudarme?",
            ),
            (
                r"please help me",
                "Por favor, ayúdeme.",
            ),
        )

        for pattern, translation in simple_patterns:
            if re.fullmatch(pattern, sentence):
                return translation

        patterns = (
            r"could you tell me where (?:the )?(.+?) is",
            r"can you tell me where (?:the )?(.+?) is",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            spanish_place = self._get_place(match.group(1))

            if spanish_place:
                if pattern.startswith("could"):
                    return (
                        f"¿Podría decirme dónde está "
                        f"{spanish_place}?"
                    )

                return f"¿Puede decirme dónde está {spanish_place}?"

        return None

    def _translate_buy_ticket(self, sentence):
        translations = {
            "where can i buy a train ticket":
                "¿Dónde puedo comprar un billete de tren?",
            "where can i buy a bus ticket":
                "¿Dónde puedo comprar un billete de autobús?",
            "where can i buy a ticket":
                "¿Dónde puedo comprar un billete?",
        }

        return translations.get(sentence)

    def _translate_lost_passport(self, sentence):
        patterns = (
            r"i have lost my passport",
            r"i lost my passport",
            r"i cannot find my passport",
            r"i can't find my passport",
        )

        for pattern in patterns:
            if re.fullmatch(pattern, sentence):
                return "He perdido mi pasaporte."

        return None

    def _translate_show_way(self, sentence):
        match = re.fullmatch(
            r"could you show me the way to (?:the )?(.+)",
            sentence,
        )

        if not match:
            return None

        spanish_place = self._get_place(match.group(1))

        if not spanish_place:
            return None

        destination = self._destination_phrase(spanish_place)
        return f"¿Podría mostrarme el camino {destination}?"

    def _translate_visit_place(self, sentence):
        """Translate requests to visit or find a known place."""
        patterns = (
            (
                r"i want to visit (?:the )?(.+?)(?: (today|tomorrow|now))?",
                "Quiero visitar",
            ),
            (
                r"i would like to visit (?:the )?(.+?)(?: (today|tomorrow|now))?",
                "Me gustaría visitar",
            ),
            (
                r"i need to find (?:a |the )?(.+)",
                "Necesito encontrar",
            ),
            (
                r"i am looking for (?:a |the )?(.+)",
                "Estoy buscando",
            ),
            (
                r"i'm looking for (?:a |the )?(.+)",
                "Estoy buscando",
            ),
        )

        for pattern, prefix in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            place_text = match.group(1).strip()
            spanish_place = self._get_place(place_text)

            if not spanish_place:
                return None

            time_word = (
                match.group(2) if len(match.groups()) > 1 else None
            )

            translated_time = {
                "today": "hoy",
                "tomorrow": "mañana",
                "now": "ahora",
            }.get(time_word)

            if prefix in ("Necesito encontrar", "Estoy buscando"):
                if spanish_place.startswith("el "):
                    spanish_place = "un " + spanish_place[3:]
                elif spanish_place.startswith("la "):
                    spanish_place = "una " + spanish_place[3:]

            result = f"{prefix} {spanish_place}."

            if translated_time:
                result = (
                    f"{prefix} {spanish_place} {translated_time}."
                )

            return result

        return None

    def _translate_nearby_place(self, sentence):
        """Translate questions about nearby travel facilities."""
        patterns = (
            r"is there (?:a |an )?(.+?) nearby",
            r"is there (?:a |an )?(.+?) near here",
            r"is there (?:a |an )?(.+?) around here",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            spanish_place = self._get_place(match.group(1))

            if spanish_place:
                if spanish_place.startswith("el "):
                    spanish_place = "un " + spanish_place[3:]
                elif spanish_place.startswith("la "):
                    spanish_place = "una " + spanish_place[3:]

                return f"¿Hay {spanish_place} cerca de aquí?"

        return None

    def _translate_basic_needs(self, sentence):
        """Translate common short travel needs and expressions."""
        translations = {
            "i am hungry": "Tengo hambre.",
            "i'm hungry": "Tengo hambre.",
            "i am thirsty": "Tengo sed.",
            "i'm thirsty": "Tengo sed.",
            "i am lost": "Estoy perdido.",
            "i'm lost": "Estoy perdido.",
            "i need help": "Necesito ayuda.",
            "i need a doctor": "Necesito un médico.",
            "i feel sick": "Me siento mal.",
            "where is the exit": "¿Dónde está la salida?",
            "where is the entrance": "¿Dónde está la entrada?",
            "thank you": "Gracias.",
            "thank you very much": "Muchas gracias.",
            "please": "Por favor.",
            "excuse me": "Disculpe.",
            "i do not understand": "No entiendo.",
            "i don't understand": "No entiendo.",
            "do you speak english": "¿Habla inglés?",
            "i speak a little spanish": "Hablo un poco de español.",
        }

        return translations.get(sentence)

    def _translate_future_travel(self, sentence):
        """Translate simple future travel sentences."""

        patterns = (
            (r"i will go to (?:the )?(.+?) tomorrow", "iré"),
            (r"i will travel to (.+?) tomorrow", "viajaré"),
            (r"i will visit (?:the )?(.+?) tomorrow", "visitaré"),
        )

        for pattern, verb in patterns:
            match = re.fullmatch(pattern, sentence)

            if not match:
                continue

            place = match.group(1).strip()
            spanish_place = self._get_place(place)

            if not spanish_place:
                spanish_place = self.destinations.get(place)

            if not spanish_place:
                return None

            if verb == "iré":
                if spanish_place.startswith("el "):
                    destination = "al " + spanish_place[3:]
                elif spanish_place.startswith("la "):
                    destination = "a la " + spanish_place[3:]
                else:
                    destination = "a " + spanish_place

                return f"Mañana iré {destination}."

            if verb == "viajaré":
                return f"Mañana viajaré a {spanish_place}."

            return f"Mañana visitaré {spanish_place}."

    def _translate_negative_booking(self, sentence):
        """Translate common negative hotel booking sentences."""

        translations = {
            "i did not book a hotel":
                "No reservé un hotel.",
            "i didn't book a hotel":
                "No reservé un hotel.",
            "i have not booked a hotel":
                "No he reservado un hotel.",
            "i haven't booked a hotel":
                "No he reservado un hotel.",
            "i don't have a hotel reservation":
                "No tengo una reserva de hotel.",
        }

        return translations.get(sentence)

    def _translate_food_question(self, sentence):
        """Translate simple questions about finding food."""

        translations = {
            "where can i buy food":
                "¿Dónde puedo comprar comida?",
            "where can i get food":
                "¿Dónde puedo conseguir comida?",
            "where can i find food":
                "¿Dónde puedo encontrar comida?",
            "where can i eat":
                "¿Dónde puedo comer?",
            "where can i buy water":
                "¿Dónde puedo comprar agua?",
        }

        return translations.get(sentence)

    def _translate_tell_me_where(self, sentence):
        """Translate indirect questions about locations."""
        patterns = (
            r"can you tell me where (?:the )?(.+?) is",
            r"could you tell me where (?:the )?(.+?) is",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)
            if match:
                place = self._get_place(match.group(1).strip())
                if place:
                    return f"¿Puedes decirme dónde está {place}?"
        return None

    def _translate_looking_for(self, sentence):
        """Translate requests for help finding a place."""
        match = re.fullmatch(
            r"i am looking for (?:the )?(.+?)",
            sentence
        )

        if match:
            place = self._get_place(match.group(1).strip())
            if place:
                return f"Estoy buscando {place}."

        return None

    def _translate_find_place(self, sentence):
        """Translate questions asking where to find a place."""
        patterns = (
            r"where can i find (?:the )?(.+)",
            r"where can i get to (?:the )?(.+)",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)
            if match:
                place = self._get_place(match.group(1).strip())
                if place:
                    return f"¿Dónde puedo encontrar {place}?"

        return None

    def _translate_know_location(self, sentence):
        """Translate questions asking if someone knows a location."""
        patterns = (
            r"do you know where (?:the )?(.+?) is",
            r"do you know where i can find (?:the )?(.+)",
        )

        for pattern in patterns:
            match = re.fullmatch(pattern, sentence)
            if match:
                place = self._get_place(match.group(1).strip())
                if place:
                    return f"¿Sabes dónde está {place}?"

        return None

    def _translate_need_to_go(self, sentence):
        """Translate requests to go to a known place."""
        match = re.fullmatch(
            r"i need to go to (?:the )?(.+)",
            sentence
        )

        if match:
            place = self._get_place(match.group(1).strip())
            if place:
                destination = self._destination_phrase(place)
                return f"Necesito ir {destination}."

        return None

    def _translate_breakfast_request(self, sentence):
        patterns = {
            "i want breakfast": "Quiero desayunar.",
            "i want lunch": "Quiero almorzar.",
            "i want dinner": "Quiero cenar.",
        }
        return patterns.get(sentence)

    def _translate_menu_request(self, sentence):
        patterns = {
            "can i see the menu": "¿Puedo ver el menú?",
            "could i see the menu": "¿Podría ver el menú?",
            "please bring me the menu": "Por favor, tráigame el menú.",
        }
        return patterns.get(sentence)

    def _translate_doctor_request(self, sentence):
        patterns = {
            "i need a doctor": "Necesito un médico.",
            "i need medicine": "Necesito medicina.",
            "where is the nearest hospital": "¿Dónde está el hospital más cercano?",
        }
        return patterns.get(sentence)

    def translate(self, text):
        """Translate a supported English travel sentence."""
        if not isinstance(text, str) or not text.strip():
            return None

        sentence = self.clean_text(text)

        # First use verified translations from the CSV.
        if sentence in self.dataset_lookup:
            return self.dataset_lookup[sentence]

        # Check whether the input is a known location.
        if sentence in self.places:
            return self.places[sentence]

        # Apply the translation rules.
        handlers = (
            self._translate_place_question,
            self._translate_indirect_place_question,
            self._translate_directions,
            self._translate_go_to_place,
            self._translate_room_request,
            self._translate_ticket_request,
            self._translate_travel_to_destination,
            self._translate_water_request,
            self._translate_help_request,
            self._translate_buy_ticket,
            self._translate_show_way,
            self._translate_lost_passport,
            self._translate_visit_place,
            self._translate_nearby_place,
            self._translate_basic_needs,
            self._translate_future_travel,
            self._translate_negative_booking,
            self._translate_food_question,
            self._translate_tell_me_where,
            self._translate_looking_for,
            self._translate_find_place,
            self._translate_know_location,
            self._translate_need_to_go,
            self._translate_breakfast_request,
            self._translate_menu_request,
            self._translate_doctor_request,
        )

        for handler in handlers:
            result = handler(sentence)

            if result:
                return result

        # Return None when the sentence is not supported.
        return None