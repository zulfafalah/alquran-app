from django.db import models
from django.utils.translation import gettext_lazy as _
from django.urls import reverse


class Theme(models.Model):
    """Model for Quran themes/topics."""

    theme_name = models.CharField(
        _("Theme Name"),
        max_length=100,
        unique=True,
        help_text=_("Name of the theme or topic")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Theme")
        verbose_name_plural = _("Themes")
        ordering = ['theme_name']
        indexes = [
            models.Index(fields=['theme_name']),
        ]

    def __str__(self):
        return self.theme_name


class Surah(models.Model):
    """Model for Quran Surahs (Chapters)."""

    number = models.PositiveIntegerField(
        _("Surah Number"),
        unique=True,
        help_text=_("The sequential number of the Surah (1-114)")
    )
    name_arabic = models.CharField(
        _("Arabic Name"),
        max_length=100,
        help_text=_("The original Arabic name of the Surah")
    )
    name_english = models.CharField(
        _("English Name"),
        max_length=100,
        help_text=_("The English translation/transliteration of the Surah name")
    )
    name_indonesian = models.CharField(
        _("Indonesian Name"),
        max_length=100,
        blank=True,
        help_text=_("The Indonesian translation of the Surah name")
    )

    REVELATION_CHOICES = [
        ('makki', _('Makki')),
        ('madani', _('Madani')),
    ]

    revelation_type = models.CharField(
        _("Revelation Type"),
        max_length=10,
        choices=REVELATION_CHOICES,
        help_text=_("Whether the Surah was revealed in Makkah or Madinah")
    )

    verse_count = models.PositiveIntegerField(
        _("Number of Verses"),
        help_text=_("Total number of verses in this Surah")
    )

    description = models.TextField(
        _("Description"),
        blank=True,
        help_text=_("Brief description or summary of the Surah")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Surah")
        verbose_name_plural = _("Surahs")
        ordering = ['number']
        indexes = [
            models.Index(fields=['number']),
            models.Index(fields=['revelation_type']),
            models.Index(fields=['name_arabic']),
            models.Index(fields=['name_english']),
        ]

    def __str__(self):
        return f"{self.number}. {self.name_arabic} ({self.name_english})"

    def get_absolute_url(self):
        return reverse('surah-detail', kwargs={'number': self.number})


class Verse(models.Model):
    """Model for individual Quran verses."""

    surah = models.ForeignKey(
        Surah,
        on_delete=models.CASCADE,
        related_name='verses',
        verbose_name=_("Surah")
    )

    themes = models.ManyToManyField(
        Theme,
        blank=True,
        related_name='verses',
        verbose_name=_("Themes"),
        help_text=_("Themes or topics associated with this verse")
    )

    number = models.PositiveIntegerField(
        _("Verse Number"),
        help_text=_("The number of the verse within the Surah")
    )

    text_arabic = models.TextField(
        _("Arabic Text"),
        help_text=_("The original Arabic text of the verse")
    )

    text_transliteration = models.TextField(
        _("Transliteration"),
        blank=True,
        help_text=_("Latin transliteration of the Arabic text")
    )

    translation_indonesian = models.TextField(
        _("Indonesian Translation"),
        blank=True,
        help_text=_("Indonesian translation of the verse")
    )

    tafsir = models.TextField(
        _("Tafsir"),
        blank=True,
        help_text=_("Commentary or explanation of the verse")
    )

    tauhid_akidah = models.TextField(
        _("Tauhid Akidah"),
        blank=True,
        help_text=_("Content related to Tauhid and Islamic creed")
    )

    fiqh_muamalah = models.TextField(
        _("Fiqh Muamalah"),
        blank=True,
        help_text=_("Content related to Islamic jurisprudence and transactions")
    )

    tarikh = models.TextField(
        _("Tarikh"),
        blank=True,
        help_text=_("Historical context and background")
    )

    quraish_shihab = models.TextField(
        _("Quraish Shihab"),
        blank=True,
        help_text=_("Commentary by M. Quraish Shihab")
    )

    kemenag_ibn_katsir_nu_online = models.TextField(
        _("Kemenag Ibn Katsir NU Online"),
        blank=True,
        help_text=_("Commentary from Kemenag Ibn Katsir NU Online")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Verse")
        verbose_name_plural = _("Ayat")
        ordering = ['surah__number', 'number']
        unique_together = ['surah', 'number']
        indexes = [
            models.Index(fields=['surah', 'number']),
            models.Index(fields=['created_at']),
            # Note: Cannot index TextField in MySQL without key length
            # For text search optimization, consider using full-text search
        ]

    def __str__(self):
        return f"{self.surah.number}:{self.number}"


class Bookmark(models.Model):
    """Model for user bookmarks of verses."""

    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='bookmarks',
        verbose_name=_("User")
    )

    verse = models.ForeignKey(
        Verse,
        on_delete=models.CASCADE,
        related_name='bookmarks',
        verbose_name=_("Verse")
    )

    notes = models.TextField(
        _("Personal Notes"),
        blank=True,
        help_text=_("Personal notes about this verse")
    )

    tags = models.CharField(
        _("Tags"),
        max_length=200,
        blank=True,
        help_text=_("Comma-separated tags for organization")
    )

    is_favorite = models.BooleanField(
        _("Is Favorite"),
        default=False,
        help_text=_("Mark as favorite bookmark")
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Bookmark")
        verbose_name_plural = _("Bookmarks")
        ordering = ['-created_at']
        unique_together = ['user', 'verse']
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['verse']),
            models.Index(fields=['created_at']),
            models.Index(fields=['is_favorite']),
            models.Index(fields=['user', 'created_at']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.verse}"
