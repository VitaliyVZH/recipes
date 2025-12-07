# # main_app/middleware.py
# from django.contrib import messages
#
#
# class ClearMessagesMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response
#
#     def __call__(self, request):
#         response = self.get_response(request)
#
#         # Очищаем сообщения после их обработки в шаблоне
#         if hasattr(request, '_messages') and request.path == '/recipe-create/':
#             storage = messages.get_messages(request)
#             storage.used = True  # Помечаем сообщения как использованные
#
#         return response