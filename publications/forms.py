from django import forms
from django.forms import inlineformset_factory
from .models import Publication, Author, PublicationAttachment

class PublicationForm(forms.ModelForm):
    class Meta:
        model = Publication
        fields = [
            'scopus_id', 'orcid', 'publication_title', 'publication_abstract',
            'published_date', 'journal', 'DOI', 'quartile',
            'is_indexed_in_WOS', 'is_indexed_in_scopus', 'is_indexed_in_SCI', 'is_indexed_in_SCIE'
        ]
        widgets = {
            'publication_title': forms.Textarea(attrs={'rows': 3}),
            'publication_abstract': forms.Textarea(attrs={'rows': 5}),
            'published_date': forms.DateInput(attrs={'type': 'date'}),
        }

class PublicationEditForm(forms.ModelForm):
    class Meta:
        model = Publication
        fields = [
            'scopus_id', 'orcid', 'publication_title', 'publication_abstract',
            'published_date', 'journal', 'DOI', 'quartile',
            'is_indexed_in_WOS', 'is_indexed_in_scopus', 'is_indexed_in_SCI', 'is_indexed_in_SCIE'
        ]
        widgets = {
            'publication_title': forms.Textarea(attrs={'rows': 3}),
            'publication_abstract': forms.Textarea(attrs={'rows': 5}),
            'published_date': forms.DateInput(attrs={'type': 'date'}),
        }

AuthorFormSet = inlineformset_factory(
    Publication, Author,
    fields=('author_name','is_first_author','is_corresponding_author'),
    extra=1, can_delete=True
)

class AttachmentForm(forms.ModelForm):
    class Meta:
        model = PublicationAttachment
        fields = ['attachment_type','file']
