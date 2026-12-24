from django.contrib import admin
from .models import Studio, Game, Genre, Platform, GameGenre, GamePlatform, LibraryEntry

admin.site.register([Studio, Game, Genre, Platform, GameGenre, GamePlatform, LibraryEntry])
