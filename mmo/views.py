import random
import string
import pytz
from allauth.account.views import login
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.utils import timezone
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.urls import reverse_lazy
from .forms import AdvertisementForm, ResponseForm, RegisterForm, ConfirmEmailForm
from .models import Advertisement, Category, Response, Newsletter, EmailConfirmation
from .filters import AdvertisementFilter


class IndexView(View):
    """Главная страница"""
    template_name = 'index.html'

    def get(self, request):
        context = {
            'current_time': timezone.now(),
            'timezones': pytz.common_timezones,
            'is_not_authors': not request.user.groups.filter(name='authors').exists()
        }
        return render(request, self.template_name, context)

    def post(self, request):
        request.session['django_timezone'] = request.POST['timezone']
        return redirect('/')


class RegisterView(CreateView):
    """Регистрация пользователя"""
    template_name = 'register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('confirm_email')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        user.save()

        """Генерация кода подтверждения"""
        code = ''.join(random.choices(string.digits, k=6))
        EmailConfirmation.objects.create(user=user, code=code)

        messages.success(self.request, 'Код подтверждения отправлен на ваш email!')
        self.request.session['user_id'] = user.id
        self.request.session['user_email'] = user.email
        return redirect('confirm_email')


class ResendConfirmationCodeView(View):
    """Повторная отправка кода подтверждения email"""

    def post(self, request):
        if 'user_id' not in request.session:
            messages.error(request, 'Сессия истекла. Пожалуйста, зарегистрируйтесь заново.')
            return redirect('register')

        user_id = request.session.get('user_id')
        user_email = request.session.get('user_email')

        try:
            EmailConfirmation.objects.filter(user_id=user_id, is_used=False).delete()

            code = ''.join(random.choices(string.digits, k=6))
            EmailConfirmation.objects.create(user_id=user_id, code=code)

            subject = 'Код подтверждения регистрации (повторная отправка)'
            message = f'''
            Ваш новый код подтверждения: {code}

            Если вы не регистрировались на нашем сайте, проигнорируйте это письмо.
            '''

            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user_email],
                fail_silently=False,
            )

            messages.success(request, 'Новый код подтверждения отправлен на ваш email!')

        except Exception as e:
            messages.error(request, f'Ошибка при отправке кода: {str(e)}')

        return redirect('confirm_email')


class SimpleConfirmEmailView(View):
    """Самая простая версия подтверждения email"""
    template_name = 'confirm_email.html'
    form_class = ConfirmEmailForm

    def get(self, request):
        if 'user_id' not in request.session:
            return redirect('register')

        return render(request, self.template_name)

    def post(self, request):
        user_id = request.session.get('user_id')
        if not user_id:
            return redirect('register')

        code = request.POST.get('code', '').strip()

        if not code or not code.isdigit() or len(code) != 6:
            messages.error(request, 'Введите 6-значный код')
            return render(request, self.template_name)

        try:
            confirmation = EmailConfirmation.objects.get(
                user_id=user_id,
                code=code,
                is_used=False
            )

            user = confirmation.user
            user.is_active = True
            user.save()

            confirmation.is_used = True
            confirmation.save()

            login(request, user)

            del request.session['user_id']

            messages.success(request, 'Регистрация завершена!')
            return redirect('index')

        except EmailConfirmation.DoesNotExist:
            messages.error(request, 'Неверный код подтверждения')
            return render(request, self.template_name)


class AdvertisementListView(ListView):
    """Список всех объявлений"""
    model = Advertisement
    template_name = 'advertisement.html'
    context_object_name = 'advertisements'
    paginate_by = 5

    def get_queryset(self):
        queryset = super().get_queryset()
        self.filterset = AdvertisementFilter(self.request.GET, queryset)
        return self.filterset.qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['filterset'] = self.filterset
        context['categories'] = Category.objects.all()
        return context


class AdvertisementDetailView(DetailView):
    """Детальная страница объявления"""
    model = Advertisement
    template_name = 'advertisement_detail.html'
    context_object_name = 'advertisement'


class AdvertisementCreateView(LoginRequiredMixin,CreateView):
    """Создание нового объявления"""
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'advertisement_create.html'
    success_url = reverse_lazy('advertisement_list')

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Объявление успешно создано!')
        return super().form_valid(form)


class AdvertisementUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование объявления"""
    model = Advertisement
    form_class = AdvertisementForm
    template_name = 'advertisement_create.html'

    def get_queryset(self):
        return super().get_queryset().filter(author=self.request.user)

    def get_success_url(self):
        return reverse_lazy('advertisement_detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        messages.success(self.request, 'Объявление успешно обновлено!')
        return super().form_valid(form)


class AdvertisementDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление объявления"""
    model = Advertisement
    template_name = 'advertisement_delete.html'
    success_url = reverse_lazy('advertisement_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Объявление успешно удалено!')
        return super().delete(request, *args, **kwargs)


class ResponseListView(LoginRequiredMixin, ListView):
    """Приватная страница с откликами на объявления пользователя"""
    model = Response
    template_name = 'response_list.html'
    context_object_name = 'responses'

    def get_queryset(self):
        queryset = Response.objects.filter(advertisement__author=self.request.user)
        advertisement_id = self.request.GET.get('advertisement')
        if advertisement_id:
            queryset = queryset.filter(advertisement_id=advertisement_id)

        return queryset.order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['user_advertisements'] = Advertisement.objects.filter(author=self.request.user)
        context['current_advertisement'] = self.request.GET.get('advertisement', '')
        return context


class ResponseCreateView(LoginRequiredMixin, CreateView):
    """Создание отклика на объявление"""
    model = Response
    form_class = ResponseForm
    template_name = 'response_create.html'

    def get_context_data(self, **kwargs):
        """Добавляем объявление в контекст шаблона"""
        context = super().get_context_data(**kwargs)
        advertisement_id = self.kwargs.get('pk')
        if advertisement_id:
            context['advertisement'] = get_object_or_404(Advertisement, pk=advertisement_id)
        return context

    def form_valid(self, form):
        advertisement = get_object_or_404(Advertisement, pk=self.kwargs['pk'])

        if Response.objects.filter(author=self.request.user, advertisement=advertisement).exists():
            messages.error(self.request, 'Вы уже оставляли отклик на это объявление!')
            return redirect('advertisement_detail', pk=advertisement.pk)

        form.instance.author = self.request.user
        form.instance.advertisement = advertisement
        messages.success(self.request, 'Отклик успешно отправлен!')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('advertisement_detail', kwargs={'pk': self.kwargs['pk']})


class ResponseDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление отклика"""
    model = Response
    template_name = 'response_delete.html'
    success_url = reverse_lazy('response_list')

    def get_queryset(self):
        return Response.objects.filter(advertisement__author=self.request.user)

    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Отклик успешно удален!')
        return super().delete(request, *args, **kwargs)


class ResponseAcceptView(LoginRequiredMixin, UpdateView):
    """Принятие отклика"""

    def post(self, request, pk):
        response = get_object_or_404(Response.objects.filter(advertisement__author=request.user), pk=pk)
        response.status = 'accepted'
        response.save()

        messages.success(request, 'Отклик принят! Автор уведомлен по email.')
        return redirect('response_list')


class ResponseRejectView(LoginRequiredMixin, UpdateView):
    """Отклонение отклика"""

    def post(self, request, pk):
        response = get_object_or_404(Response.objects.filter(advertisement__author=request.user), pk=pk)
        response.status = 'rejected'
        response.save()

        messages.success(request, 'Отклик отклонен! Автор уведомлен по email.')
        return redirect('response_list')


class NewsletterCreateView(LoginRequiredMixin, CreateView):
    """Создание новостной рассылки (для администраторов)"""
    model = Newsletter
    template_name = 'newsletter_create.html'
    fields = ['title', 'content']
    success_url = reverse_lazy('newsletter_list')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff and not request.user.groups.filter(name='newsletter_senders').exists():
            messages.error(request, 'У вас нет прав для создания рассылок!')
            return redirect('index')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        messages.success(self.request, 'Рассылка создана! Теперь вы можете отправить её.')
        return super().form_valid(form)


class NewsletterListView(LoginRequiredMixin, ListView):
    """Список всех новостных рассылок"""
    model = Newsletter
    template_name = 'newsletter_list.html'
    context_object_name = 'newsletters'
    paginate_by = 10

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff and not request.user.groups.filter(name='newsletter_senders').exists():
            messages.error(request, 'У вас нет прав для просмотра рассылок!')
            return redirect('index')
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Newsletter.objects.all().order_by('-created_at')


class NewsletterSendView(LoginRequiredMixin, View):
    """Отправка новостной рассылки всем пользователям"""

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff and not request.user.groups.filter(name='newsletter_senders').exists():
            messages.error(request, 'У вас нет прав для отправки рассылок!')
            return redirect('index')
        return super().dispatch(request, *args, **kwargs)

    def post(self, request, pk):
        newsletter = get_object_or_404(Newsletter, pk=pk)

        if newsletter.is_sent:
            messages.warning(request, 'Эта рассылка уже была отправлена ранее!')
            return redirect('newsletter_list')

        try:
            newsletter.send_newsletter()
            messages.success(request, f'Рассылка "{newsletter.title}" успешно отправлена всем пользователям!')
        except Exception as e:
            messages.error(request, f'Ошибка при отправке рассылки: {str(e)}')

        return redirect('newsletter_list')


class NewsletterDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление новостной рассылки"""
    model = Newsletter
    template_name = 'newsletter_delete.html'
    success_url = reverse_lazy('newsletter_list')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_staff and not request.user.groups.filter(name='newsletter_senders').exists():
            messages.error(request, 'У вас нет прав для удаления рассылок!')
            return redirect('index')
        return super().dispatch(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        newsletter = self.get_object()
        if newsletter.is_sent:
            messages.warning(request, 'Нельзя удалить уже отправленную рассылку!')
            return redirect('newsletter_list')

        messages.success(request, 'Рассылка успешно удалена!')
        return super().delete(request, *args, **kwargs)


