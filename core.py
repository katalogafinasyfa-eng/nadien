import json
from pathlib import Path
import re

# =============================
# LOAD DATA
# =============================
BASE_DIR = Path(__file__).resolve().parent
FAQ_FILE = BASE_DIR / "faq_toko.json"

with FAQ_FILE.open("r", encoding="utf-8") as f:
    DATA = json.load(f)

FAQS = DATA["faq"]
BAD_WORDS = DATA["bad_words"]

# =============================
# SYNONYM (BIAR TERLIHAT PINTAR)
# =============================
SYNONYMS = {
    "buka": ["open", "mulai", "operasional"],
    "tutup": ["close", "selesai"],
    "alamat": ["lokasi", "tempat", "dimana"],
    "order": ["pesan", "beli", "pemesanan"],
    "produk": ["jual", "barang", "seragam", "baju"]
}

# =============================
# UTIL FUNCTION
# =============================
def normalize_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return text.strip()


def expand_text(text: str) -> str:
    words = text.split()
    expanded = words[:]

    for w in words:
        for key, syns in SYNONYMS.items():
            if w == key or w in syns:
                expanded.extend([key] + syns)

    return " ".join(set(expanded))


def contains_bad_word(text: str) -> bool:
    text = normalize_text(text)
    for word in BAD_WORDS:
        if re.search(rf"\b{re.escape(word)}\b", text):
            return True
    return False


def calculate_score(text: str, keywords: list) -> int:
    score = 0
    for kw in keywords:
        kw_norm = normalize_text(kw)
        if kw_norm in text:
            score += len(kw_norm.split()) * 2
    return score

# =============================
# MAIN BOT LOGIC
# =============================
def get_bot_reply(user_message: str) -> str:
    text = expand_text(normalize_text(user_message or ""))

    # 🚫 FILTER KATA KASAR
    if contains_bad_word(text):
        return (
            "🙏 Mohon maaf, kami belum dapat memproses pesan yang mengandung bahasa kurang sopan.\n\n"
            "Kami dengan senang hati siap membantu jika menggunakan bahasa yang sopan 😊\n"
            "Silakan tanyakan seputar cara order, jam operasional, alamat, atau produk yang tersedia."
        )

    # 👋 INPUT SANGAT PENDEK
    if len(text.split()) <= 2:
        return (
            "Halo 😊\n"
            "Silakan tanyakan informasi berikut:\n"
            "• Jam buka toko\n"
            "• Cara order\n"
            "• Produk apa saja\n"
            "• Alamat toko Vivian Collection"
        )

    # 👋 SAPAAN
    if any(s in text for s in ["halo", "hai", "assalamualaikum", "pagi", "siang", "sore", "malam"]):
        return (
            "Halo 👋 Selamat datang di Vivian Collection\n"
            "Silakan tanyakan jam operasional, cara order, alamat, atau produk kami 😊"
        )

    # 🔥 MULTI-INTENT FAQ
    matched_answers = []

    for faq in FAQS:
        score = calculate_score(text, faq["keywords"])
        if score > 0:
            matched_answers.append(faq["answer"])

    if matched_answers:
        return "\n\n".join(matched_answers[:2])

    # ❓ FALLBACK CERDAS
    return (
        "Saya siap membantu 😊\n\n"
        "Silakan tanyakan salah satu berikut:\n"
        "• Jam operasional toko\n"
        "• Cara order atau pemesanan\n"
        "• Produk / seragam yang tersedia\n"
        "• Alamat Toko Vivian Collection\n\n"
        "Contoh: *jam buka dan alamat toko*"
    )
