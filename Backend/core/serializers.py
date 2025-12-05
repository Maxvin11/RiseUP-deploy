from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Task

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = ('id','username','email','password')

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email'),
            password=validated_data['password']
        )
        return user

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id','username','email')

from rest_framework import serializers
from .models import Task, Option

class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ["id", "text", "correct"]

class TaskSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True, required=False)

    class Meta:
        model = Task
        fields = ["id", "title", "type", "category", "correct_short", "created_at", "scheduled_time", "options"]

    def create(self, validated_data):
        options_data = validated_data.pop("options", [])
        task = Task.objects.create(**validated_data)
        for opt in options_data:
            Option.objects.create(task=task, **opt)
        return task

    def update(self, instance, validated_data):
        options_data = validated_data.pop("options", None)
        instance.title = validated_data.get("title", instance.title)
        instance.type = validated_data.get("type", instance.type)
        instance.category = validated_data.get("category", instance.category)
        instance.correct_short = validated_data.get("correct_short", instance.correct_short)
        instance.save()
        if options_data is not None:
            instance.options.all().delete()
            for opt in options_data:
                Option.objects.create(task=instance, **opt)
        return instance
