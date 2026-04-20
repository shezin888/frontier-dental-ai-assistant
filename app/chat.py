from fastapi import APIRouter
from pydantic import BaseModel

from app.retrieval_service import retrieve_context
from app.llm_service import generate_answer

router = APIRouter()


class ChatRequest(BaseModel):
    user_message: str
    session_id: str


GREETINGS = {
    "hi", "hello", "hey", "good morning", "good afternoon", "good evening",
    "bonjour", "salut", "bonsoir"
}

ESCALATION_KEYWORDS = [
    "my order",
    "order number",
    "refund",
    "damaged",
    "wrong item",
    "payment failed",
    "cancel order",
    "return issue",
    "not delivered",
    "missing item",
    "speak to someone",
    "talk to someone",
    "human agent",
    "representative",
    "customer service",
    "urgent",
    "ma commande",
    "numéro de commande",
    "remboursement",
    "endommagé",
    "mauvais article",
    "paiement échoué",
    "annuler la commande",
    "problème de retour",
    "non livré",
    "article manquant",
    "parler à quelqu'un",
    "agent humain",
    "service client",
]

IN_SCOPE_KEYWORDS = [
    "frontier dental",
    "product", "products", "item", "items", "supply", "supplies",
    "shipping", "delivery", "ship", "return", "refund", "exchange",
    "track", "tracking", "order", "quote", "price", "pricing",
    "contact", "support", "email", "phone", "location",
    "account", "customer", "checkout", "payment", "invoice",
    "produit", "produits", "article", "articles", "fourniture", "fournitures",
    "livraison", "expédition", "retour", "remboursement", "échange",
    "suivi", "commande", "devis", "prix", "tarif",
    "contact", "assistance", "courriel", "email", "téléphone", "adresse",
    "compte", "client", "paiement", "facture",
]


def detect_language(message: str) -> str:
    msg = message.lower()

    french_markers = [
        "bonjour", "salut", "bonsoir", "commande", "livraison", "expédition",
        "retour", "remboursement", "produit", "produits", "suivi",
        "courriel", "téléphone", "adresse", "comment", "où", "est-ce",
        "puis-je", "devis", "prix"
    ]

    if any(word in msg for word in french_markers):
        return "fr"

    return "en"


def should_escalate(message: str) -> bool:
    msg = message.lower()
    return any(keyword in msg for keyword in ESCALATION_KEYWORDS)


def is_in_scope(message: str) -> bool:
    msg = message.lower()
    return any(keyword in msg for keyword in IN_SCOPE_KEYWORDS)


def is_invalid_query(message: str) -> bool:
    msg = message.strip().lower()

    if not any(c.isalnum() for c in msg):
        return True

    return False


def is_greeting(message: str) -> bool:
    msg = message.lower().strip()
    words = msg.split()

    return (
        any(word in GREETINGS for word in words) or
        any(msg.startswith(greet) for greet in GREETINGS)
    )


@router.post("/chat")
def chat(req: ChatRequest):
    user_message = req.user_message.strip()
    language = detect_language(user_message)

    if is_invalid_query(user_message):
        return {
            "answer": (
                "Pourriez-vous reformuler votre question ?"
                if language == "fr"
                else "Could you please rephrase your question?"
            ),
            "sources": [],
            "handoff_required": False,
        }

    if is_greeting(user_message):
        return {
            "answer": (
                "Bonjour ! Comment puis-je vous aider aujourd'hui ?"
                if language == "fr"
                else "Hello! How can I assist you today?"
            ),
            "sources": [],
            "handoff_required": False,
        }

    if not is_in_scope(user_message):
        return {
            "answer": (
                "Désolé, je peux seulement aider avec les questions sur Frontier Dental, comme les produits, la livraison, les retours et l'assistance."
                if language == "fr"
                else "Sorry, I can only help with Frontier Dental questions like products, shipping, returns, and support."
            ),
            "sources": [],
            "handoff_required": False,
        }

    if should_escalate(user_message):
        return {
            "answer": (
                "Désolé, cette demande peut nécessiter l'aide de notre équipe de support. Veuillez fournir votre nom, votre email et votre numéro de commande (si applicable), et nous vous contacterons dans un délai de 24 heures ouvrables."
                if language == "fr"
                else "Sorry, this may need help from our support team. Please provide your name, email, and order number (if applicable), and we'll contact you within 24 business hours."
            ),
            "sources": [],
            "handoff_required": True,
        }

    retrieved = retrieve_context(user_message, top_k=1)

    if not retrieved:
        return {
            "answer": (
                "Désolé, je n'ai pas trouvé d'information pour cette question. Je peux vous aider avec les produits, la livraison, les retours et le support. Pour toute autre demande, veuillez nous contacter."
                if language == "fr"
                else "Sorry, I couldn't find information for that question. I can help with products, shipping, returns, and support. For anything else, please contact us."
            ),
            "sources": [],
            "handoff_required": True,
        }

    top_distance = retrieved[0].get("distance")
    if top_distance is not None and top_distance > 1.8:
        return {
            "answer": (
                "Je ne suis pas certain d'avoir trouvé la bonne information. Veuillez nous contacter pour obtenir de l'aide."
                if language == "fr"
                else "I'm not confident I found the right information. Please contact support for further help."
            ),
            "sources": [],
            "handoff_required": True,
        }

    answer = generate_answer(user_message, retrieved, language)

    sources = [
        {
            "title": item["metadata"].get("title", ""),
            "url": item["metadata"].get("url", ""),
            "distance": item.get("distance"),
        }
        for item in retrieved
    ]

    return {
        "answer": answer,
        "sources": sources,
        "handoff_required": False,
    }