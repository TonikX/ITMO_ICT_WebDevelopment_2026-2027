"""Описания ответов, которые сервисы собирают без ModelSerializer."""
from drf_spectacular.extensions import OpenApiViewExtension
from drf_spectacular.utils import extend_schema
from rest_framework import serializers


class StockRow(serializers.Serializer):
    hall_id = serializers.IntegerField()
    hall_name = serializers.CharField()
    copies = serializers.IntegerField()
    available = serializers.IntegerField()


class ReaderCount(serializers.Serializer):
    count = serializers.IntegerField()


class EducationStats(serializers.Serializer):
    total = serializers.IntegerField()
    percentages = serializers.DictField(child=serializers.FloatField())


class DailyTotals(serializers.Serializer):
    books = serializers.IntegerField()
    readers = serializers.IntegerField()


class HallTotals(DailyTotals):
    hall_id = serializers.IntegerField()
    hall_name = serializers.CharField()


class ReportDay(serializers.Serializer):
    date = serializers.DateField()
    halls = HallTotals(many=True)
    total = DailyTotals()


class HallRegistrations(ReaderCount):
    hall_id = serializers.IntegerField()
    hall_name = serializers.CharField()


class Registrations(serializers.Serializer):
    halls = HallRegistrations(many=True)
    total = serializers.IntegerField()


class MonthlyReport(serializers.Serializer):
    year = serializers.IntegerField()
    month = serializers.IntegerField()
    daily = ReportDay(many=True)
    new_readers = Registrations()


class ExcludedReaders(serializers.Serializer):
    excluded = serializers.ListField(child=serializers.IntegerField())


class TokenLogoutSchema(OpenApiViewExtension):
    target_class = 'djoser.views.TokenDestroyView'

    def view_replacement(self):
        class Logout(self.target_class):
            @extend_schema(summary='Завершить сеанс и отозвать токен', request=None, responses={204: None})
            def post(self, request, *args, **kwargs):
                return super().post(request, *args, **kwargs)
        return Logout


class Credentials(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)


class LoginResponse(serializers.Serializer):
    auth_token = serializers.CharField()


class TokenLoginSchema(OpenApiViewExtension):
    target_class = 'djoser.views.TokenCreateView'

    def view_replacement(self):
        class Login(self.target_class):
            @extend_schema(summary='Получить токен', auth=[], request=Credentials, responses={200: LoginResponse})
            def post(self, request, *args, **kwargs):
                return super().post(request, *args, **kwargs)
        return Login
