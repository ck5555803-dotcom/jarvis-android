"""
Offline Translator (Feature 39): Hindi <-> English + Hinglish, bina internet.
Phrasebook-based, halka (5GB RAM target). Jo shabd na mile wo waisa hi
rehta hai - galat anuvaad nahi banata (seedha sach, "pakka nahi" style).
API pehle wali hi rakhi hai taaki translator_screen na toote.
"""

import re
from typing import Dict, List, Optional
from utils.logger import logger

# Roman Hindi -> English (ummeed wale phrases pehle, longest-match chalega)
ROMAN_HI_EN = {
    "kaise ho aap": "how are you", "kaise ho": "how are you",
    "kya haal hai": "how are you", "theek hai": "it is fine",
    "dhanyavaad": "thank you", "shukriya": "thank you",
    "namaste": "hello", "namaskar": "hello", "swagat hai": "welcome",
    "madad karo": "help me", "madad chahiye": "I need help",
    "paani chahiye": "I need water", "khana chahiye": "I need food",
    "ruk jao": "stop", "band ho jao": "shut down", "chalo chalein": "let us go",
    "samajh gaya": "I understood", "mujhe nahi pata": "I do not know",
    "pakka nahi": "not sure", "aag lagi hai": "there is a fire",
    "haan": "yes", "nahi": "no", "nahin": "no", "achha": "good",
    "bura": "bad", "bada": "big", "chhota": "small", "naya": "new",
    "purana": "old", "madad": "help", "bachao": "save me",
    "aag": "fire", "paani": "water", "khana": "food", "roti": "bread",
    "chai": "tea", "doodh": "milk", "sabzi": "vegetable", "bhook": "hunger",
    "aspataal": "hospital", "aspatal": "hospital", "dava": "medicine",
    "dawai": "medicine", "doctor": "doctor", "bimari": "illness",
    "bukhaar": "fever", "dard": "pain", "chot": "injury",
    "aage": "ahead", "peeche": "behind", "baayein": "left",
    "daayein": "right", "dayein": "right", "seedha": "straight",
    "sidha": "straight", "raasta": "road", "rasta": "road",
    "pita": "father", "mata": "mother", "maa": "mother", "bhai": "brother",
    "behen": "sister", "beta": "son", "beti": "daughter",
    "aaj": "today", "kal": "tomorrow", "subah": "morning",
    "dopahar": "afternoon", "shaam": "evening", "raat": "night",
    "aap": "you", "tum": "you", "main": "I", "mera": "my", "aapka": "your",
    "ji": "respected", "sir": "sir", "madam": "madam",
    "bijli": "electricity", "mobile": "mobile", "phone": "phone",
    "ghar": "home", "gaon": "village", "sheher": "city",
    "bachcha": "child", "buzurg": "elderly person", "surakshit": "safe",
    "khatra": "danger", "band": "closed", "khula": "open",
}
# English -> Devanagari Hindi (aam shabd; baaki English hi rehta hai)
EN_HI_DEV = {
    "hello": "नमस्ते", "thank you": "धन्यवाद", "welcome": "स्वागत है",
    "help": "मदद", "help me": "मेरी मदद करो", "water": "पानी",
    "food": "खाना", "yes": "हाँ", "no": "नहीं", "good": "अच्छा",
    "bad": "बुरा", "fire": "आग", "stop": "रूको", "go": "चलो",
    "road": "रास्ता", "hospital": "अस्पताल", "doctor": "डॉक्टर",
    "medicine": "दवाई", "today": "आज", "tomorrow": "कल",
    "morning": "सुबह", "evening": "शाम", "night": "रात",
    "mother": "माँ", "father": "पिता", "brother": "भाई",
    "sister": "बहन", "child": "बच्चा", "home": "घर",
    "safe": "सुरक्षित", "danger": "खतरा", "please": "कृपया",
    "i need water": "मुझे पानी चाहिए", "i need food": "मुझे खाना चाहिए",
}
# Devanagari shabd -> Roman (taaki Devanagari input bhi samajh aaye)
DEV_ROMAN = {
    "नमस्ते": "namaste", "धन्यवाद": "dhanyavaad", "मदद": "madad",
    "पानी": "paani", "खाना": "khana", "हाँ": "haan", "नहीं": "nahi",
    "अच्छा": "achha", "आग": "aag", "रूको": "ruk jao", "रास्ता": "raasta",
    "अस्पताल": "aspataal", "डॉक्टर": "doctor", "दवाई": "dawai",
    "आज": "aaj", "कल": "kal", "सुबह": "subah", "शाम": "shaam",
    "रात": "raat", "माँ": "maa", "पिता": "pita", "भाई": "bhai",
    "बहन": "behen", "बच्चा": "bachcha", "घर": "ghar", "बचाओ": "bachao",
    "ठीक": "theek hai", "कैसे": "kaise", "हो": "ho", "क्या": "kya",
    "है": "", "बिजली": "bijli", "सुरक्षित": "surakshit", "खतरा": "khatra",
}
PUNCT = ".,!?;:\"'()[]"


def _tokens(text: str) -> List[str]:
    return [t.strip(PUNCT) for t in text.lower().split() if t.strip(PUNCT)]


def _longest_replace(tokens: List[str], mapping: Dict[str, str]) -> List[str]:
    """Greedy longest-phrase match; na mile to shabd waisa hi."""
    keys = sorted(mapping, key=lambda k: -len(k.split()))
    max_w = max((len(k.split()) for k in keys), default=1)
    out, i = [], 0
    while i < len(tokens):
        hit = None
        for w in range(min(max_w, len(tokens) - i), 0, -1):
            cand = " ".join(tokens[i:i + w])
            if cand in mapping:
                hit, hit_w = mapping[cand], w
                break
        if hit is not None:
            if hit:
                out.append(hit)
            i += hit_w
        else:
            out.append(tokens[i])
            i += 1
    return out


class OfflineTranslator:
    """Offline Hindi-English-Hinglish translator (phrasebook)."""

    def __init__(self):
        self.hindi_to_english = dict(ROMAN_HI_EN)
        self.english_to_hindi = dict(EN_HI_DEV)
        self.hinglish_patterns = {k: v for k, v in DEV_ROMAN.items()}

    def _to_roman_tokens(self, text: str) -> List[str]:
        toks = []
        for t in _tokens(text):
            if any("\u0900" <= c <= "\u097F" for c in t):
                toks.extend(DEV_ROMAN.get(t, t).split())
            else:
                toks.append(t)
        return toks

    def translate_hindi_to_english(self, text: str) -> str:
        try:
            return " ".join(_longest_replace(self._to_roman_tokens(text), self.hindi_to_english))
        except Exception as e:
            logger.error(f"Hindi->English fail: {e}", feature="offline_translator")
            return text

    def translate_english_to_hindi(self, text: str) -> str:
        try:
            return " ".join(_longest_replace(_tokens(text), self.english_to_hindi))
        except Exception as e:
            logger.error(f"English->Hindi fail: {e}", feature="offline_translator")
            return text

    def translate_hinglish_to_hindi(self, text: str) -> str:
        """Roman Hindi shabd Devanagari me; English shabd waisa hi."""
        try:
            rev = {v: k for k, v in DEV_ROMAN.items() if v}
            toks = self._to_roman_tokens(text)
            # pehle poore phrases ki devanagari, phir ek-ek shabd
            pairs = [("theek hai", "ठीक है"), ("kaise ho", "कैसे हो"),
                     ("kya haal hai", "क्या हाल है"), ("dhanyavaad", "धन्यवाद"),
                     ("madad karo", "मदद करो"), ("paani chahiye", "पानी चाहिए")]
            out, i = [], 0
            joined = " ".join(toks)
            for roman, dev in pairs:
                if roman in joined:
                    out = joined.replace(roman, dev).split()
                    return " ".join(out)
            for t in toks:
                out.append(rev.get(t, t))
            return " ".join(out)
        except Exception as e:
            logger.error(f"Hinglish->Hindi fail: {e}", feature="offline_translator")
            return text

    def detect_language(self, text: str) -> str:
        toks = _tokens(text)
        has_dev = any("\u0900" <= c <= "\u097F" for c in text)
        hi = sum(1 for t in toks if t in self.hindi_to_english)
        en = sum(1 for t in toks if t in self.english_to_hindi and re.fullmatch(r"[a-z]+", t))
        if has_dev and (en or hi):
            return "hinglish"
        if has_dev:
            return "hindi"
        if hi and en:
            return "hinglish"
        if hi:
            return "hindi"
        return "english"

    def auto_translate(self, text: str, target_language: str = None) -> str:
        target = (target_language or "").lower()
        if target == "english":
            return self.translate_hindi_to_english(text)
        if target in ("hindi", "hinglish"):
            return self.translate_hinglish_to_hindi(text) \
                if self.detect_language(text) == "hinglish" \
                else self.translate_english_to_hindi(text)
        lang = self.detect_language(text)
        if lang == "hindi":
            return self.translate_hindi_to_english(text)
        if lang == "hinglish":
            return self.translate_hinglish_to_hindi(text)
        return self.translate_english_to_hindi(text)

    def translate_for_response(self, text: str, user_language: str) -> str:
        lang = (user_language or "").lower()
        if lang == "hindi":
            return self.translate_english_to_hindi(text)
        if lang == "hinglish":
            return self.translate_hinglish_to_hindi(text)
        return text

    def add_translation(self, hindi: str, english: str) -> bool:
        try:
            self.hindi_to_english[hindi.lower().strip()] = english.lower().strip()
            logger.info(f"Translation added: {hindi}->{english}", feature="offline_translator")
            return True
        except Exception as e:
            logger.error(f"add_translation fail: {e}", feature="offline_translator")
            return False

    def get_translation_count(self) -> int:
        return len(self.hindi_to_english)

    def get_common_phrases(self) -> Dict[str, List[str]]:
        return {
            "greetings": ["namaste", "kaise ho", "dhanyavaad", "swagat hai"],
            "emergency": ["madad karo", "bachao", "aag", "paani chahiye"],
            "directions": ["aage", "peeche", "baayein", "daayein", "seedha"],
            "family": ["pita", "mata", "bhai", "behen"],
            "food": ["khana", "paani", "chai", "doodh"],
        }


def handle_translate_command(command: str) -> Optional[str]:
    """Jarvis voice/chat ke liye: 'translate X english me' / 'anuvaad karo X'.
    Command na ho to None (taaki jarvis aage badhe)."""
    low = command.lower()
    if not any(k in low for k in ("translate", "anuvaad", "anuwad", "tarjuma")):
        return None
    text = re.sub(r"translate|anuvaad karo|anuwad karo|anuvaad|tarjuma karo", "", low).strip(" :")
    target = "english" if "english" in low else ("hindi" if "hindi" in low else None)
    if not text:
        return "Sir, kya anuvaad karun? Boliye: translate paani chahiye english me."
    out = offline_translator.auto_translate(text, target)
    return f"Sir, anuvaad: {out}"


offline_translator = OfflineTranslator()
