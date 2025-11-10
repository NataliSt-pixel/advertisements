from rest_framework import serializers
from .models import Advertisement, AdvertisementStatusChoices
from django.contrib.auth.models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username']


class AdvertisementSerializer(serializers.ModelSerializer):
    creator = UserSerializer(read_only=True)

    class Meta:
        model = Advertisement
        fields = ['id', 'title', 'description', 'status', 'creator', 'created_at', 'updated_at']
        read_only_fields = ['creator', 'created_at', 'updated_at']

    def validate(self, data):
        if self.instance is None and data.get('status') == AdvertisementStatusChoices.OPEN:
            user = self.context['request'].user
            if user.is_authenticated:
                open_ads_count = Advertisement.objects.filter(
                    creator=user,
                    status=AdvertisementStatusChoices.OPEN
                ).count()
                if open_ads_count >= 10:
                    raise serializers.ValidationError(
                        "Нельзя иметь больше 10 открытых объявлений"
                    )
        return data

    def create(self, validated_data):
        validated_data['creator'] = self.context['request'].user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if validated_data.get('status') == AdvertisementStatusChoices.OPEN:
            user = self.context['request'].user
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status=AdvertisementStatusChoices.OPEN
            ).exclude(id=instance.id).count()
            if open_ads_count >= 10:
                raise serializers.ValidationError(
                    "Нельзя иметь больше 10 открытых объявлений"
                )
        return super().update(instance, validated_data)