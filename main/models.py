from django.db import models


class Project(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    image = models.ImageField(upload_to='projects/', blank=True)
    tags = models.CharField(max_length=200, blank=True, help_text="Vergul bilan: HTML5, CSS3, JavaScript")
    demo_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)

    def tag_list(self):
        """'HTML5, CSS3, JS' -> ['HTML5', 'CSS3', 'JS']"""
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]

    def __str__(self):
        return self.title


class Service(models.Model):
    ICON_CHOICES = [
        ('layers', 'Qatlamlar (Landing page)'),
        ('pen', 'Qalam (Dizayn)'),
        ('mobile', 'Telefon (Responsive)'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    icon = models.CharField(max_length=20, choices=ICON_CHOICES, default='layers')

    def __str__(self):
        return self.title


class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name} — {self.email}'
