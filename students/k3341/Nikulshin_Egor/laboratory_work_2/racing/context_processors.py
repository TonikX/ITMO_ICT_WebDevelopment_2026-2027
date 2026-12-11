
from .models import Driver


def driver_status(request):
    has_driver = False

    if request.user.is_authenticated:
        has_driver = Driver.objects.filter(
            user_id=request.user.id
        ).exists()

    return {
        'has_driver': has_driver
    }
