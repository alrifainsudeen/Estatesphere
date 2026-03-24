import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from .models import ChatSession, ChatMessage
from .bot_logic import get_bot_response


def _get_or_create_session(request):
    """Get or create a chat session for the current user/visitor."""
    if request.user.is_authenticated:
        session, _ = ChatSession.objects.get_or_create(
            user=request.user,
            defaults={'session_key': request.session.session_key or ''}
        )
    else:
        # Anonymous session
        if not request.session.session_key:
            request.session.create()
        key = request.session.session_key
        session, _ = ChatSession.objects.get_or_create(
            session_key=key,
            user=None,
            defaults={}
        )
    return session


@require_http_methods(["POST"])
def chat_send(request):
    """POST /chat/ — receive user message, return bot response."""
    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
    except (json.JSONDecodeError, KeyError):
        return JsonResponse({'error': 'Invalid request.'}, status=400)

    if not user_message:
        return JsonResponse({'error': 'Message cannot be empty.'}, status=400)

    if len(user_message) > 1000:
        return JsonResponse({'error': 'Message too long.'}, status=400)

    session = _get_or_create_session(request)

    # Save user message
    ChatMessage.objects.create(session=session, sender='user', message=user_message)

    # Get recent history for context
    recent = session.messages.order_by('-timestamp')[:10]
    history = [{'sender': m.sender, 'message': m.message} for m in reversed(recent)]

    # Get bot response
    bot_reply = get_bot_response(user_message, history)

    # Save bot message
    bot_msg = ChatMessage.objects.create(session=session, sender='bot', message=bot_reply)

    return JsonResponse({
        'reply': bot_reply,
        'timestamp': bot_msg.timestamp.strftime('%H:%M'),
    })


@require_http_methods(["GET"])
def chat_history(request):
    """GET /chat/history/ — retrieve message history."""
    session = _get_or_create_session(request)
    messages = session.messages.order_by('timestamp')[:50]
    data = [
        {
            'sender': m.sender,
            'message': m.message,
            'timestamp': m.timestamp.strftime('%H:%M'),
        }
        for m in messages
    ]
    return JsonResponse({'messages': data})


@require_http_methods(["POST"])
def chat_clear(request):
    """POST /chat/clear/ — clear chat history for the session."""
    session = _get_or_create_session(request)
    session.messages.all().delete()
    return JsonResponse({'status': 'cleared'})
