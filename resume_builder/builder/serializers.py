from rest_framework import serializers

from . import models


class ResumeSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Resume
        fields = "__all__"
        read_only_fields = ("user",)
