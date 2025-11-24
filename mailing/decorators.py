from functools import wraps
from django.contrib.auth.decorators import user_passes_test

def manager_required(view_func):
    """Декоратор: доступ только для менеджеров"""
    def check_manager(user):
        return user.is_authenticated and (
            user.is_staff or
            user.groups.filter(name='Менеджер').exists()
        )
    return user_passes_test(check_manager)(view_func)