from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from .models import Bus, BusType, Driver, DriverClass, SalaryRate
from .serializers import *


class BusAPIView(generics.ListCreateAPIView):
    queryset = Bus.objects.all()
    serializer_class = BusSerializer

class BusByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Bus.objects.all()
    serializer_class = BusSerializer
    lookup_field = 'id'

class BusDeleteAPIView(generics.DestroyAPIView):
    queryset = Bus.objects.all()
    serializer_class = BusSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.is_active = False
        instance.save()
        return Response(status=204)


class BusTypeAPIView(generics.ListCreateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer


class BusTypeByIdAPIView(generics.UpdateAPIView):
    queryset = BusType.objects.all()
    serializer_class = BusTypeSerializer
    lookup_field = 'id'


class DriverAPIView(generics.ListCreateAPIView):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer

class DriverByIdAPIView(generics.RetrieveUpdateAPIView):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer
    lookup_field = 'id'

class DriverDeleteAPIView(generics.DestroyAPIView):
    queryset = Driver.objects.all()
    serializer_class = DriverDeleteSerializer
    lookup_field = 'id'

    def delete(self, request, *args, **kwargs):
           instance = self.get_object()
           instance.is_active = False
           instance.save()
           return Response(status=204)


class DriverClassAPIView(generics.ListCreateAPIView):
    queryset = DriverClass.objects.all()
    serializer_class = DriverClassSerializer


class SalaryRateAPIView(generics.ListCreateAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer


class SalaryRateByIdAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = SalaryRate.objects.all()
    serializer_class = SalaryRateSerializer
    lookup_field = 'id'