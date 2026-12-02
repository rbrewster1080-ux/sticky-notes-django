from django.db import models


class Note(models.Model):
    """One saved note; Django supplies its integer primary key."""

    title = models.CharField(max_length=255)
    content = models.TextField()

    class Meta:
        ordering = ['-pk']

    def __str__(self):
        return self.title
