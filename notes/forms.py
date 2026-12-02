from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    """Validate required input before a view saves it."""

    class Meta:
        model = Note
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Give it a title'}),
            'content': forms.Textarea(attrs={'rows': 8}),
        }
        help_texts = {'title': 'Required. Up to 255 characters.'}
