from django.urls import path
from . import views

urlpatterns = [
    path('', views.chat_send, name='chat_send'),
    path('history/', views.chat_history, name='chat_history'),
    path('clear/', views.chat_clear, name='chat_clear'),
]
