from django.utils import timezone
from .models import UserActivity

class UserActivityMiddleware:
    """
    Middleware to track user activity for each request.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if request.user.is_authenticated and getattr(request.user, 'role', None) == 'Developer':
            # Update last seen
            request.user.last_login = timezone.now()  # optional
            request.user.save(update_fields=['last_login'])
            
            # Log page visit
            UserActivity.objects.create(
                user=request.user,
                last_seen=timezone.now(),
                activity='Visited Page',
                page_name=getattr(request.resolver_match, 'url_name', ''),
                page_url=request.build_absolute_uri()
            )

        return response