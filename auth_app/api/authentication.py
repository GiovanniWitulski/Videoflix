from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.exceptions import AuthenticationFailed

class CustomCookieAuthentication(JWTAuthentication):
    """
    Custom authentication backend that retrieves the JWT access token from HTTP-only cookies
    instead of the Authorization header.
    """
    def authenticate(self, request):
        """
        Authenticates the user based on the 'access_token' cookie.

        Description:
        Attempts to retrieve the 'access_token' from the request cookies. If found,
        it validates the token using the parent JWTAuthentication logic.

        Args:
        - `request`: The HTTP request object.

        Returns:
        - `tuple`: (User, Token) if authentication is successful.
        - `None`: If no token is found in cookies or authentication fails (allows other auth classes to try).
        """
        raw_token = request.COOKIES.get('access_token')
        
        if raw_token is None:
            return None

        try:
            validated_token = self.get_validated_token(raw_token)
            return self.get_user(validated_token), validated_token
        except AuthenticationFailed:
            return None