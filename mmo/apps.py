from django.apps import AppConfig


class BulletinBoardConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'mmo'

    def ready(self):
        import mmo.signals
