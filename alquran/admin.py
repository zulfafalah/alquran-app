from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db import models
from unfold.admin import ModelAdmin, TabularInline
from unfold.contrib.filters.admin import RangeDateFilter
from unfold.decorators import display

from .models import Surah, Verse, Bookmark, Theme


@admin.register(Theme)
class ThemeAdmin(ModelAdmin):
    """Enhanced admin for Theme model with django-unfold."""

    list_display = [
        'theme_name',
        'verses_count',
        'created_at'
    ]
    search_fields = ['theme_name']
    ordering = ['theme_name']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 50  # Limit items per page

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('theme_name',),
            'classes': ('tab',),
        }),
        (_('Timestamps'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('tab',),
        }),
    )

    def get_queryset(self, request):
        """Optimize queryset with annotation."""
        return super().get_queryset(request).annotate(
            verses_count_annotated=models.Count('verses')
        )

    @display(description=_("Jumlah Ayat"), ordering='verses_count_annotated')
    def verses_count(self, obj):
        """Display the count of verses for this theme."""
        return getattr(obj, 'verses_count_annotated', 0)


class VerseInline(TabularInline):
    """Inline admin for verses within a Surah."""
    model = Verse
    extra = 0
    max_num = 10  # Limit inline items
    fields = ['number', 'text_arabic_short', 'translation_indonesian_short']
    readonly_fields = ['created_at', 'updated_at', 'text_arabic_short', 'translation_indonesian_short']
    per_page = 20

    def text_arabic_short(self, obj):
        """Show shortened Arabic text."""
        if obj.text_arabic:
            return obj.text_arabic[:50] + "..." if len(obj.text_arabic) > 50 else obj.text_arabic
        return "-"
    text_arabic_short.short_description = "Arabic (Preview)"

    def translation_indonesian_short(self, obj):
        """Show shortened translation."""
        if obj.translation_indonesian:
            return obj.translation_indonesian[:50] + "..." if len(obj.translation_indonesian) > 50 else obj.translation_indonesian
        return "-"
    translation_indonesian_short.short_description = "Translation (Preview)"

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('surah').only(
            'id', 'number', 'text_arabic', 'translation_indonesian', 'surah__name_arabic'
        )


@admin.register(Surah)
class SurahAdmin(ModelAdmin):
    """Enhanced admin for Surah model with django-unfold."""

    list_display = [
        'display_name_with_flag',
        'number',
        'revelation_type_badge',
        'verse_count',
        'verses_progress',
        'created_at'
    ]
    list_filter = [
        'revelation_type',
        ('created_at', RangeDateFilter),
    ]
    search_fields = ['name_arabic', 'name_english', 'name_indonesian', 'description']
    ordering = ['number']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 25  # Limit items per page

    fieldsets = (
        (_('Basic Information'), {
            'fields': ('number', 'name_arabic', 'name_english', 'name_indonesian'),
            'classes': ('tab',),
        }),
        (_('Details'), {
            'fields': ('revelation_type', 'verse_count', 'description'),
            'classes': ('tab',),
        }),
    )

    inlines = [VerseInline]

    # Unfold specific settings
    list_filter_submit = True
    list_fullwidth = True

    def get_queryset(self, request):
        """Optimize queryset with annotations."""
        return super().get_queryset(request).annotate(
            actual_verse_count=models.Count('verses')
        )

    @display(description=_('Name'), ordering='name_arabic')
    def display_name_with_flag(self, obj):
        """Display name with Islamic symbol and clickable link to edit."""
        surah_url = reverse('admin:alquran_surah_change', args=[obj.pk])
        return format_html(
            '<a href="{}" style="text-decoration: none; display: inline-block; '
            'background: linear-gradient(135deg, #2D5A27 0%, #4A7C59 100%); '
            'color: white; padding: 8px 14px; border-radius: 8px; font-weight: bold; '
            'transition: all 0.3s ease; box-shadow: 0 2px 6px rgba(45, 90, 39, 0.2); '
            'min-width: 200px; text-align: center;" '
            'onmouseover="this.style.transform=\'translateY(-2px)\'; this.style.boxShadow=\'0 4px 12px rgba(45, 90, 39, 0.3)\';" '
            'onmouseout="this.style.transform=\'translateY(0)\'; this.style.boxShadow=\'0 2px 6px rgba(45, 90, 39, 0.2)\';" '
            'title="Klik untuk melihat dan mengedit detail surah">'
            '<div style="display: flex; align-items: center; justify-content: center; gap: 8px;">'
            '<span style="font-size: 1.2em;">☪</span>'
            '<div>'
            '<div style="font-size: 1em; font-weight: bold;">{}</div>'
            '<div style="font-size: 0.85em; opacity: 0.9;">{}</div>'
            '</div>'
            '<span style="font-size: 0.9em;">✏️</span>'
            '</div>'
            '</a>',
            surah_url,
            obj.name_arabic,
            obj.name_english
        )

    @display(description=_('Type'), ordering='revelation_type')
    def revelation_type_badge(self, obj):
        """Display revelation type with colored badge."""
        color = '#2D5A27' if obj.revelation_type == 'makki' else '#1B365D'
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 8px; '
            'border-radius: 4px; font-size: 0.8em;">{}</span>',
            color,
            obj.get_revelation_type_display()
        )

    @display(description=_('Progress Ayat'))
    def verses_progress(self, obj):
        """Show verse completion progress."""
        verse_count = getattr(obj, 'actual_verse_count', 0)
        total_verses = obj.verse_count
        percentage = (verse_count / total_verses * 100) if total_verses > 0 else 0

        return format_html(
            '<div style="width: 100px; background: #f0f0f0; border-radius: 10px; overflow: hidden;">'
            '<div style="width: {}%; background: #2D5A27; height: 20px; border-radius: 10px;"></div>'
            '</div><small>{}/{} ayat</small>',
            percentage,
            verse_count,
            total_verses
        )


@admin.register(Verse)
class VerseAdmin(ModelAdmin):
    """Enhanced admin for Verse model with django-unfold."""

    list_display = [
        'display_reference',
        'display_themes_count',
        'display_arabic_preview',
        'display_translation_preview',
        'created_at'
    ]
    list_filter = [
        'surah',
        'themes',
        ('created_at', RangeDateFilter)
    ]
    search_fields = [
        'number',
        'text_arabic',
        'translation_indonesian',
        'text_transliteration',
    ]
    ordering = ['surah__number', 'number']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 50  # Limit items per page
    list_select_related = ['surah']

    fieldsets = (
        (_('Reference'), {
            'fields': ('surah', 'number', 'themes'),
            'classes': ('tab',),
        }),
        (_('Arabic Text'), {
            'fields': ('text_arabic', 'text_transliteration'),
            'classes': ('tab',),
        }),
        (_('Translations'), {
            'fields': ('translation_indonesian',),
            'classes': ('tab',),
        }),
        (_('Commentary & Media'), {
            'fields': ('tafsir', 'tauhid_akidah', 'fiqh_muamalah', 'tarikh', 'quraish_shihab', 'kemenag_ibn_katsir_nu_online'),
            'classes': ('tab',),
        }),
    )

    # Unfold specific settings
    list_filter_submit = True
    list_fullwidth = True

    def get_queryset(self, request):
        """Optimize queryset with select_related and prefetch_related."""
        return super().get_queryset(request).select_related('surah').prefetch_related('themes').annotate(
            themes_count=models.Count('themes')
        )

    @display(description=_('Reference'), ordering='surah__number')
    def display_reference(self, obj):
        """Display verse reference with clickable link to edit the verse."""
        verse_url = reverse('admin:alquran_verse_change', args=[obj.pk])
        return format_html(
            '<a href="{}" style="text-decoration: none; display: inline-flex; align-items: center; '
            'background: linear-gradient(135deg, #2D5A27 0%, #4A7C59 100%); '
            'color: white; padding: 6px 12px; border-radius: 6px; font-weight: bold; '
            'transition: all 0.3s ease; box-shadow: 0 2px 4px rgba(45, 90, 39, 0.2);" '
            'onmouseover="this.style.transform=\'translateY(-1px)\'; this.style.boxShadow=\'0 4px 8px rgba(45, 90, 39, 0.3)\';" '
            'onmouseout="this.style.transform=\'translateY(0)\'; this.style.boxShadow=\'0 2px 4px rgba(45, 90, 39, 0.2)\';" '
            'title="Klik untuk melihat dan mengedit detail ayat">'
            '📖 {}:{} '
            '<span style="margin-left: 6px; font-size: 0.9em;">✏️</span>'
            '</a>',
            verse_url,
            obj.surah.number,
            obj.number
        )

    @display(description=_('Themes'), ordering='themes_count')
    def display_themes_count(self, obj):
        """Display theme names instead of count."""
        themes = obj.themes.all()
        if not themes:
            return format_html('<span style="color: #999;">-</span>')

        theme_badges = []
        for theme in themes:
            theme_badges.append(
                format_html(
                    '<span style="background-color: #2D5A27; color: white; padding: 2px 6px; '
                    'border-radius: 3px; font-size: 0.75em; margin-right: 4px; '
                    'display: inline-block; margin-bottom: 2px;">{}</span>',
                    theme.theme_name
                )
            )

        return mark_safe(''.join(theme_badges))

    @display(description=_('Arabic Text'))
    def display_arabic_preview(self, obj):
        """Display truncated Arabic text."""
        text = obj.text_arabic or ''
        if len(text) > 50:
            text = text[:50] + '...'
        return format_html(
            '<div style="font-family: \'Amiri\', serif; font-size: 1.1em; '
            'direction: rtl; text-align: right;">{}</div>',
            text
        )

    @display(description=_('Translation'))
    def display_translation_preview(self, obj):
        """Display truncated translation."""
        translation = obj.translation_indonesian or ''
        if len(translation) > 80:
            translation = translation[:80] + '...'
        return format_html('<div style="font-style: italic;">{}</div>', translation)


@admin.register(Bookmark)
class BookmarkAdmin(ModelAdmin):
    """Enhanced admin for Bookmark model with django-unfold."""

    list_display = [
        'display_user_verse',
        'display_tags',
        'is_favorite_badge',
        'created_at'
    ]
    list_filter = [
        'user',
        'verse__surah',
        'is_favorite',
        ('created_at', RangeDateFilter),
    ]
    search_fields = [
        'user__username',
        'user__email',
        'verse__text_arabic',
        'verse__translation_indonesian',
        'notes',
        'tags'
    ]
    ordering = ['-created_at']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        (_('Bookmark Details'), {
            'fields': ('user', 'verse'),
            'classes': ('tab',),
        }),
        (_('Personal Notes'), {
            'fields': ('notes', 'tags', 'is_favorite'),
            'classes': ('tab',),
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('tab', 'collapse'),
        }),
    )

    # Unfold specific settings
    list_filter_submit = True
    list_fullwidth = True

    @display(description=_('User & Verse'), ordering='user__username')
    def display_user_verse(self, obj):
        """Display user and verse reference."""
        user_url = reverse('admin:users_user_change', args=[obj.user.pk])
        return format_html(
            '<div><a href="{}" style="color: #2D5A27; font-weight: bold;">{}</a></div>'
            '<div style="font-size: 0.9em; color: #666;">📖 {}</div>',
            user_url,
            obj.user.username,
            obj.verse
        )

    @display(description=_('Tags'))
    def display_tags(self, obj):
        """Display tags as badges."""
        if not obj.tags:
            return '-'

        tags = [tag.strip() for tag in obj.tags.split(',') if tag.strip()]
        tag_html = []

        for tag in tags[:3]:  # Show only first 3 tags
            tag_html.append(
                format_html(
                    '<span style="background: #2D5A27; color: white; '
                    'padding: 2px 6px; border-radius: 10px; font-size: 0.8em; '
                    'margin-right: 4px;">{}</span>',
                    tag
                )
            )

        if len(tags) > 3:
            tag_html.append(f'<small>+{len(tags)-3} more</small>')

        return mark_safe(''.join(tag_html))

    @display(description=_('Favorite'), boolean=True)
    def is_favorite_badge(self, obj):
        """Display favorite status."""
        return obj.is_favorite

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'verse', 'verse__surah')
