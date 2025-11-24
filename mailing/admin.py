from django.contrib import admin
from .models import Client, Message, Mailing, MailingLog


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('email', 'full_name', 'comment_preview')
    search_fields = ('email', 'full_name')
    list_filter = ('full_name',)
    fieldsets = (
        (None, {
            'fields': ('email', 'full_name')
        }),
        ('Дополнительно', {
            'fields': ('comment',),
            'classes': ('collapse',)
        }),
    )

    def comment_preview(self, obj):
        return obj.comment[:50] + '...' if obj.comment and len(obj.comment) > 50 else obj.comment or '-'
    comment_preview.short_description = 'Комментарий'


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_at')
    search_fields = ('subject', 'body')
    readonly_fields = ('created_at',)
    fieldsets = (
        (None, {
            'fields': ('subject', 'body')
        }),
        ('Информация', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'start_datetime',
        'end_datetime',
        'status',
        'message',
        'created_at'
    )
    list_display_links = ('id', 'message')  # Ссылка на редактирование
    list_filter = ('status', 'start_datetime', 'end_datetime')
    search_fields = ('message__subject', 'message__body')
    readonly_fields = ('status', 'created_at')
    filter_horizontal = ('clients',)  # Удобный виджет для выбора получателей
    fieldsets = (
        (None, {
            'fields': ('start_datetime', 'end_datetime', 'message')
        }),
        ('Получатели', {
            'fields': ('clients',),
            'description': 'Выберите клиентов, которые получат это сообщение.'
        }),
        ('Информация', {
            'fields': ('status', 'created_at'),
            'classes': ('collapse',)
        }),
    )

    def get_readonly_fields(self, request, obj=None):
        # После создания статус нельзя менять вручную
        if obj:
            return self.readonly_fields + ('start_datetime', 'end_datetime', 'message')
        return self.readonly_fields

@admin.register(MailingLog)
class MailingLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'mailing', 'sent_at', 'status', 'short_response')
    list_filter = ('status', 'sent_at', 'mailing')
    search_fields = ('mailing__message__subject', 'server_response')
    readonly_fields = ('mailing', 'sent_at', 'status', 'server_response')
    list_per_page = 25

    def short_response(self, obj):
        if obj.server_response:
            return obj.server_response[:50] + '...' if len(obj.server_response) > 50 else obj.server_response
        return '-'
    short_response.short_description = 'Ответ сервера'