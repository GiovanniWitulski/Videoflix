from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.serializers import TokenRefreshSerializer
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.contrib.auth import get_user_model
from django.utils.encoding import force_bytes, force_str
from django.core.mail import send_mail
from rest_framework.permissions import AllowAny
from django.conf import settings
from django.contrib.auth.tokens import default_token_generator
from .serializers import RegisterSerializer
from .utils import account_activation_token, send_html_email

User = get_user_model()

class RegisterView(APIView):
    """
    Handles password reset requests.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Sends a password reset link to the user's email.

        Request Body:
        - `email` (str): The email address of the user.

        Success Response:
        - Status Code: 200 OK
        - Body: {"detail": "If an account exists, an email has been sent."}
        """
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token = account_activation_token.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))

            activation_link = f"{settings.FRONTEND_URL}/pages/auth/activate.html?uid={uid}&token={token}"
            try:
                send_html_email(
                'Activate Your Account',
                'emails/activation_email.html',
                {'activation_link': activation_link, 'username': user.username},
                [user.email]
            )
            except Exception as e:
                print(f"Error sending email: {e}")
            
            return Response({
                "user": {"id": user.id, "email": user.email},
                "token": token 
            }, status=status.HTTP_201_CREATED)

        return Response({"error": "Please check your input and try again."}, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    """
    Handles user authentication and token issuance.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Authenticates the user and returns JWT tokens.

        Description:
        Validates the provided credentials. If valid, it returns the user's information and sets the JWT `access_token` and `refresh_token` as HTTP-Only cookies.

        Request Body:
        - `email` (str): The user's email address.
        - `password` (str): The user's password.

        Success Response:
        - Status Code: 200 OK
        - Body: {"detail": "Login successful", "user": {"id": user.id, "username": user.email}}
        - Cookies Set: `access_token`, `refresh_token` (HTTPOnly).

        Error Responses:
        - 401 Unauthorized: Invalid credentials.
        """
        email = request.data.get('email')
        password = request.data.get('password')
        user = authenticate(username=email, password=password)

        if user:
            refresh = RefreshToken.for_user(user)
            response = Response({
                "detail": "Login successful",
                "user": {"id": user.id, "username": user.email}
            }, status=status.HTTP_200_OK)
            
            response.set_cookie('access_token', str(refresh.access_token), httponly=True)
            response.set_cookie('refresh_token', str(refresh), httponly=True)
            return response
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

class LogoutView(APIView):
    """
    Handles user logout.
    """
    def post(self, request):
        """
        Logs out the user by invalidating the authentication tokens.

        Description:
        Retrieves the `refresh_token` from the cookies and adds it to the blacklist to invalidate it. Subsequently deletes both `access_token` and `refresh_token` cookies.

        Permissions:
        - Requires a valid Refresh Token in cookies.

        Success Response:
        - Status Code: 200 OK
        - Body: {"detail": "Logout successful!"}
        - Cookies Deleted: `access_token`, `refresh_token`
        """
        try:
            refresh_token = request.COOKIES.get('refresh_token')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
        except Exception as e:
            pass
            
        response = Response({"detail": "Logout successful!"}, status=status.HTTP_200_OK)
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')
        return response

class CookieTokenRefreshView(APIView):
    """
    Handles the refreshing of access tokens.
    """
    def post(self, request):
        """
        Issues a new access token using an existing refresh token.

        Description:
        Reads the `refresh_token` from the HTTP-Only cookie. If valid, it generates a new `access_token` and updates the corresponding cookie.

        Permissions:
        - Requires a valid Refresh Token in cookies.

        Success Response:
        - Status Code: 200 OK
        - Body: {"detail": "Token refreshed", "access": "<new_access_token>"}
        - Cookies Set: Updates `access_token`.

        Error Responses:
        - 401 Unauthorized: No refresh token provided or token is invalid.
        """
        refresh_token = request.COOKIES.get('refresh_token')
        
        if not refresh_token:
            return Response({"error": "No refresh token provided"}, status=status.HTTP_401_UNAUTHORIZED)

        try:
            serializer = TokenRefreshSerializer(data={'refresh': refresh_token})
            serializer.is_valid(raise_exception=True)
            new_access_token = serializer.validated_data['access']
            
            response = Response({"detail": "Token refreshed", "access": new_access_token}, status=status.HTTP_200_OK)
            response.set_cookie('access_token', new_access_token, httponly=True)
            return response
        except (TokenError, InvalidToken):
            return Response({"error": "Invalid refresh token"}, status=status.HTTP_401_UNAUTHORIZED)

class PasswordResetView(APIView):
    """
    Handles requests to initiate the password reset process.
    """
    permission_classes = [AllowAny]

    def post(self, request):
        """
        Sends a password reset link to the user.

        Description:
        Accepts an email address. If a user with that email exists, sends an email containing a link with a unique token to reset the password.

        Request Body:
        - `email` (str): The email address of the user.

        Success Response:
        - Status Code: 200 OK
        - Body: {"detail": "If an account exists, an email has been sent."}
        """
        email = request.data.get('email')
        response_data = {"detail": "If an account exists, an email has been sent."}
        
        try:
            user = User.objects.get(email=email)
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            reset_link = f"{settings.FRONTEND_URL}/pages/auth/confirm_password.html?uid={uid}&token={token}"
            
            send_html_email(
                'Password Reset',
                'emails/password_reset_email.html',
                {'reset_link': reset_link},
                [email]
            )
        except User.DoesNotExist:
            pass
            
        return Response(response_data, status=status.HTTP_200_OK)

class PasswordResetConfirmView(APIView):
    """
    Handles the final step of the password reset process.
    """
    permission_classes = [AllowAny]
    
    def get(self, request, uidb64, token):
        """
        Provides information on how to perform the password reset.

        Description:
        Used to verify that the endpoint is reachable. Directs the user/frontend to use the POST method.

        Success Response:
        - Status Code: 200 OK
        """
        return Response({"message": "Please use POST method to reset your password with new_password and confirm_password in the request body."}, status=status.HTTP_200_OK)
    
    def post(self, request, uidb64, token):
        """
        Resets the user's password using a valid token.

        Description:
        Decodes the user ID and validates the reset token. If valid, sets the new password for the user.

        URL Parameters:
        - `uidb64`: Base64 encoded User ID.
        - `token`: Password reset token.

        Request Body:
        - `new_password` (str): The new password.
        - `confirm_password` (str): Confirmation of the new password.

        Success Response:
        - Status Code: 200 OK
        - Body: {"detail": "Your Password has been successfully reset."}

        Error Responses:
        - 400 Bad Request: Passwords do not match, invalid link/UID, or invalid token.
        """
        new_password = request.data.get('new_password')
        confirm_password = request.data.get('confirm_password')
        
        if not new_password or new_password != confirm_password:
             return Response({"error": "Passwords are missing or do not match."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response({"error": "Invalid link"}, status=status.HTTP_400_BAD_REQUEST)

        if default_token_generator.check_token(user, token):
            user.set_password(new_password)
            user.save()
            return Response({"detail": "Your Password has been successfully reset."}, status=status.HTTP_200_OK)
        
        return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)
    
class ActivateView(APIView):
    """
    Handles user account activation.
    """
    permission_classes = [AllowAny]

    def get(self, request, uidb64, token):
        """
        Activates the user account using the token sent via email.

        URL Parameters:
        - `uidb64`: Base64 encoded User ID.
        - `token`: Activation token.

        Success Response:
        - Status Code: 200 OK
        - Body: {"message": "Account successfully activated."}
        
        Error Responses:
        - 400 Bad Request: Activation failed (invalid link or expired).
        """
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and account_activation_token.check_token(user, token):
            user.is_active = True
            user.save()
            return Response({"message": "Account successfully activated."}, status=status.HTTP_200_OK)
        else:
            return Response({"error": "Activation failed. The link is invalid or has expired."}, status=status.HTTP_400_BAD_REQUEST)