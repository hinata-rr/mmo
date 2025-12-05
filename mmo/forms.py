import re

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import Advertisement, Response
from ckeditor_uploader.widgets import CKEditorUploadingWidget


class AdvertisementForm(forms.ModelForm):
    """Форма создания объявления с ПРОСТЫМ текстовым полем"""

    class Meta:
        model = Advertisement
        fields = ['title', 'content', 'category']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите заголовок объявления',
                'autocomplete': 'off'
            }),
            'content': forms.Textarea(attrs={  # ПРОСТОЙ Textarea вместо CKEditor
                'class': 'form-control',
                'rows': 15,
                'placeholder': 'Напишите текст объявления. Для вставки картинок используйте HTML: <img src="ссылка_на_картинку">'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select',
                'style': 'cursor: pointer;'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['content'].label = 'Содержание объявления'
        self.fields['content'].help_text = '''
        <div class="alert alert-info mt-2">
            <strong>Как добавить картинку:</strong> Вставьте HTML код: &lt;img src="https://ваш-сайт.ru/картинка.jpg"&gt;<br>
            <strong>Как добавить видео:</strong> Вставьте iframe с YouTube
        </div>
        '''

        self.fields['category'].required = True
        self.fields['category'].empty_label = "Выберите категорию"
        self.fields['title'].help_text = 'Кратко опишите суть объявления'

class ResponseForm(forms.ModelForm):
    """Форма создания отклика"""
    content = forms.CharField(
        label='Текст отклика',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Напишите ваш отклик здесь...'
        }),
        max_length=1000,
        min_length=10
    )

    class Meta:
        model = Response
        fields = ['content']
        labels = {
            'content': 'Содержание отклика',
        }


class RegisterForm(UserCreationForm):
    """Форма регистрации с обязательным email"""
    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите ваш email',
            'autocomplete': 'email'
        })
    )

    username = forms.CharField(
        label='Имя пользователя',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Придумайте имя пользователя',
            'autocomplete': 'username'
        }),
        help_text='Обязательное поле. Не более 150 символов. Только буквы, цифры и @/./+/-/_'
    )

    password1 = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите пароль',
            'autocomplete': 'new-password'
        }),
        help_text='''
        <ul>
            <li>Пароль не должен быть слишком похож на другую вашу личную информацию.</li>
            <li>Пароль должен содержать как минимум 8 символов.</li>
            <li>Пароль не должен быть слишком простым и распространенным.</li>
            <li>Пароль не может состоять только из цифр.</li>
        </ul>
        '''
    )

    password2 = forms.CharField(
        label='Подтверждение пароля',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Повторите пароль',
            'autocomplete': 'new-password'
        }),
        help_text='Введите тот же пароль, что и выше, для подтверждения.'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Переопределяем help_text для password1
        self.fields['password1'].help_text = self.fields['password1'].help_text

    def clean_email(self):
        """Валидация email"""
        email = self.cleaned_data.get('email')

        if not email:
            raise ValidationError('Email обязателен для регистрации')

        # Проверка уникальности email
        if User.objects.filter(email=email).exists():
            raise ValidationError('Пользователь с таким email уже зарегистрирован')

        # Проверка формата email
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            raise ValidationError('Введите корректный email адрес')

        return email

    def clean(self):
        """Дополнительная валидация всей формы"""
        cleaned_data = super().clean()

        # Проверка совпадения паролей
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error('password2', "Пароли не совпадают")

        return cleaned_data

    def save(self, commit=True):
        """Сохранение пользователя с email"""
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']

        if commit:
            user.save()

        return user


class ConfirmEmailForm(forms.Form):
    """Форма для ввода кода подтверждения email"""
    code = forms.CharField(
        label='Код подтверждения',
        max_length=6,
        min_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Введите 6-значный код',
            'style': 'letter-spacing: 10px; text-align: center; font-size: 24px;',
            'autocomplete': 'off',
            'autofocus': 'autofocus'
        }),
        help_text='Введите 6-значный код, который был отправлен на ваш email'
    )

    def __init__(self, *args, **kwargs):
        self.user_id = kwargs.pop('user_id', None)
        super().__init__(*args, **kwargs)

    def clean_code(self):
        """Валидация кода подтверждения"""
        code = self.cleaned_data.get('code')

        # Проверка формата кода
        if not code.isdigit():
            raise ValidationError('Код должен содержать только цифры')

        if len(code) != 6:
            raise ValidationError('Код должен состоять из 6 цифр')

        return code