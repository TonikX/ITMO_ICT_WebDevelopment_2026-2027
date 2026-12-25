from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.db import transaction
from rest_framework import serializers
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView


class ProfileSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name", "roles")

    def get_roles(self, user):
        roles = ["dean", "dispatcher"]
        if user.is_superuser:
            return roles
        return list(user.groups.filter(name__in=roles).values_list("name", flat=True))


class Profile(APIView):
    def get(self, request):
        return Response(ProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class PasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(trim_whitespace=False)
    new_password = serializers.CharField(trim_whitespace=False)

    def validate(self, attrs):
        user = self.context["user"]
        if not user.check_password(attrs["current_password"]):
            raise serializers.ValidationError("Неверный текущий пароль.")
        if attrs["current_password"] == attrs["new_password"]:
            raise serializers.ValidationError("Введите другой пароль.")
        validate_password(attrs["new_password"], user)
        return attrs


class Password(APIView):
    @transaction.atomic
    def post(self, request):
        user = request.user
        form = PasswordSerializer(data=request.data, context={"user": user})
        form.is_valid(raise_exception=True)
        user.set_password(form.validated_data["new_password"])
        user.save(update_fields=["password"])
        Token.objects.filter(user=user).delete()
        return Response(status=204)
