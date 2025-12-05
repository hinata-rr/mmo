from django.urls import path
from . import views

urlpatterns = [
    # Главная страница
    path('', views.IndexView.as_view(), name='index'),

    # Регистрация и подтверждение email
    path('register/', views.RegisterView.as_view(), name='register'),
    path('confirm-email/', views.SimpleConfirmEmailView.as_view(), name='confirm_email'),
    path('resend-code/', views.ResendConfirmationCodeView.as_view(), name='resend_code'),

    # Объявления
    path('advertisements/', views.AdvertisementListView.as_view(), name='advertisement_list'),
    path('advertisement/<int:pk>/', views.AdvertisementDetailView.as_view(), name='advertisement_detail'),
    path('advertisement/create/', views.AdvertisementCreateView.as_view(), name='advertisement_create'),
    path('advertisement/<int:pk>/edit/', views.AdvertisementUpdateView.as_view(), name='advertisement_update'),
    path('advertisement/<int:pk>/delete/', views.AdvertisementDeleteView.as_view(), name='advertisement_delete'),

    # Отклики
    path('responses/', views.ResponseListView.as_view(), name='response_list'),
    path('advertisement/<int:pk>/response/', views.ResponseCreateView.as_view(), name='response_create'),
    path('response/<int:pk>/delete/', views.ResponseDeleteView.as_view(), name='response_delete'),
    path('response/<int:pk>/accept/', views.ResponseAcceptView.as_view(), name='response_accept'),
    path('response/<int:pk>/reject/', views.ResponseRejectView.as_view(), name='response_reject'),

    # Рассылки (для администраторов)
    path('newsletters/', views.NewsletterListView.as_view(), name='newsletter_list'),
    path('newsletter/create/', views.NewsletterCreateView.as_view(), name='newsletter_create'),
    path('newsletter/<int:pk>/send/', views.NewsletterSendView.as_view(), name='newsletter_send'),
    path('newsletter/<int:pk>/delete/', views.NewsletterDeleteView.as_view(), name='newsletter_delete'),
]
