from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import User
from .permissions import master_of, role_of


class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField()
    workshop = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "phone", "role", "workshop"]
        read_only_fields = ["id", "username"]

    def get_role(self, user) -> str:
        return role_of(user)

    def get_workshop(self, user) -> str | None:
        master = master_of(user)
        return master.name if master else None


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name", "phone", "password"]

    def validate(self, attrs):
        # те же проверки пароля, что и на сайте
        profile = {key: value for key, value in attrs.items() if key != "password"}
        try:
            validate_password(attrs["password"], User(**profile))
        except DjangoValidationError as error:
            raise serializers.ValidationError({"password": list(error.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
