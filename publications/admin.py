from django.contrib import admin
from .models import School, Department, Staff, Publication, Author, PublicationAttachment

class AuthorInline(admin.TabularInline):
    model = Author
    extra = 0

class AttachmentInline(admin.TabularInline):
    model = PublicationAttachment
    extra = 0

@admin.register(Publication)
class PublicationAdmin(admin.ModelAdmin):
    list_display = ('publication_title','staff','journal','DOI','quartile','published_date',
                    'is_indexed_in_WOS','is_indexed_in_scopus','is_indexed_in_SCI','is_indexed_in_SCIE')
    search_fields = ('publication_title','DOI','journal','staff__first_name','staff__last_name','scopus_id')
    list_filter = ('quartile','is_indexed_in_WOS','is_indexed_in_scopus','is_indexed_in_SCI','is_indexed_in_SCIE')
    inlines = [AuthorInline, AttachmentInline]

admin.site.register(School)
admin.site.register(Department)
admin.site.register(Staff)
