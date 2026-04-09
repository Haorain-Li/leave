from rest_framework.authentication import SessionAuthentication


class CsrfExemptSessionAuthentication(SessionAuthentication):
    """跳过CSRF验证的Session认证"""
    def enforce_csrf(self, request):
        return  # 跳过CSRF验证
