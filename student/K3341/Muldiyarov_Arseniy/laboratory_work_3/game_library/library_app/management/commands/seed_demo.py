from datetime import date
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from library_app.models import Studio, Genre, Platform, Game, GameGenre, GamePlatform, LibraryEntry


class Command(BaseCommand):
    help = 'Добавляет учебный каталог и примеры записей библиотеки.'

    def add_arguments(self, parser):
        parser.add_argument('--username', help='Добавить примеры существующему пользователю.')

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        selected_user = None
        if options['username']:
            try:
                selected_user = User.objects.get(username=options['username'])
            except User.DoesNotExist:
                raise CommandError('Пользователь не найден.')

        platforms = {name: Platform.objects.get_or_create(name=name)[0]
                     for name in ['PC', 'PlayStation 5', 'Nintendo Switch', 'Xbox Series']}
        genres = {name: Genre.objects.get_or_create(name=name)[0]
                  for name in ['RPG', 'Adventure', 'Platformer', 'Strategy']}
        releases = []
        # Названия и даты условные, используются только для демонстрации API.
        for title, studio_name, country, description, game_genres, editions in [
            ('Moonlit Harbor', 'Northwind Studio', 'Finland', 'Приключение в портовом городе.',
             ['Adventure', 'RPG'], [('PC', date(2024, 5, 10)), ('PlayStation 5', date(2024, 6, 8))]),
            ('Amber Trail', 'Northwind Studio', 'Finland', 'Путешествие через лесные острова.',
             ['Adventure', 'Platformer'], [('Nintendo Switch', date(2025, 3, 1)), ('PC', date(2025, 3, 1))]),
            ('Iron Garden', 'Copper Fox', 'Canada', 'Ролевая игра о путешествиях по заброшенным садам.',
             ['RPG'], [('PC', date(2023, 9, 15))]),
        ]:
            studio, _ = Studio.objects.get_or_create(name=studio_name, defaults={'country': country})
            game, _ = Game.objects.get_or_create(studio=studio, title=title,
                                                 defaults={'description': description})
            for name in game_genres:
                GameGenre.objects.get_or_create(game=game, genre=genres[name])
            for name, release_date in editions:
                release, _ = GamePlatform.objects.get_or_create(game=game, platform=platforms[name],
                                                                 defaults={'release_date': release_date})
                releases.append(release)

        # Учебные аккаунты нужны для агрегации; войти под ними нельзя.
        for username, indexes in [('sample_alex', [0, 1, 2]), ('sample_kate', [0, 4])]:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_unusable_password()
                user.save(update_fields=['password'])
            for i in indexes:
                LibraryEntry.objects.get_or_create(user=user, game_platform=releases[i],
                    defaults={'status': 'playing', 'minutes': 90 + i * 30, 'rating': 7 + i % 3})

        if selected_user:
            for i, defaults in [
                (0, {'status': 'playing', 'minutes': 120, 'rating': 8}),
                (2, {'status': 'completed', 'minutes': 300, 'rating': 9, 'completed_on': timezone.localdate()}),
                (4, {'status': 'planned'}),
            ]:
                LibraryEntry.objects.get_or_create(user=selected_user, game_platform=releases[i],
                                                   defaults=defaults)
        self.stdout.write(self.style.SUCCESS('Учебные данные готовы.'))
