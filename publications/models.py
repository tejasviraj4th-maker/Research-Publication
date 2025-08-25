from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from .validators import validate_attachment

class School(models.Model):
    name = models.CharField(max_length=200, unique=True)
    def __str__(self): return self.name

class Department(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='departments')
    name = models.CharField(max_length=200)
    class Meta:
        unique_together = ('school','name')
    def __str__(self): return f"{self.school} - {self.name}"

class Staff(models.Model):
    TEACHING = 'TEACHING'
    NON_TEACHING = 'NON-TEACHING'
    STAFF_TYPE_CHOICES = [(TEACHING,'Teaching'),(NON_TEACHING,'Non-Teaching')]
    staff_id = models.CharField(primary_key=True, max_length=32)  # MAHE_ID
    user = models.OneToOneField(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='staff_profile')
    staff_type = models.CharField(max_length=20, choices=STAFF_TYPE_CHOICES, default=TEACHING)
    academic_rank_id = models.CharField(max_length=50, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField()
    mobile = models.CharField(max_length=20, blank=True)
    cabin_location = models.CharField(max_length=120, blank=True)
    examduty_workload = models.IntegerField(default=0)
    school = models.ForeignKey(School, on_delete=models.SET_NULL, null=True, related_name='staff')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, related_name='staff')
    def __str__(self): return f"{self.staff_id} - {self.first_name} {self.last_name}".strip()

class Publication(models.Model):
    QUARTILE_CHOICES = [('Q1','Q1'),('Q2','Q2'),('Q3','Q3'),('Q4','Q4')]
    scopus_id = models.CharField(max_length=100, blank=True)
    orcid = models.CharField(max_length=50, blank=True)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, related_name='publications')
    publication_title = models.TextField()
    publication_abstract = models.TextField(blank=True)
    published_date = models.DateField(default=timezone.now)
    journal = models.CharField(max_length=255, blank=True)
    DOI = models.CharField(max_length=255, blank=True, unique=True)
    quartile = models.CharField(max_length=2, choices=QUARTILE_CHOICES, blank=True)
    is_indexed_in_WOS = models.BooleanField(default=False)
    is_indexed_in_scopus = models.BooleanField(default=False)
    is_indexed_in_SCI = models.BooleanField(default=False)
    is_indexed_in_SCIE = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        indexes=[models.Index(fields=['DOI']),models.Index(fields=['scopus_id']),models.Index(fields=['published_date'])]
    def __str__(self): return self.publication_title[:60]

class Author(models.Model):
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='authors')
    author_name = models.CharField(max_length=150)
    is_first_author = models.BooleanField(default=False)
    is_corresponding_author = models.BooleanField(default=False)
    def __str__(self): return self.author_name

class PublicationAttachment(models.Model):
    PDF, JPEG = 1, 2
    ATTACHMENT_TYPE_CHOICES = [(PDF,'PDF'),(JPEG,'JPEG')]
    publication = models.ForeignKey(Publication, on_delete=models.CASCADE, related_name='attachments')
    attachment_type = models.IntegerField(choices=ATTACHMENT_TYPE_CHOICES, default=PDF)
    file = models.FileField(upload_to='attachments/', validators=[validate_attachment])
    uploaded_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"Attachment {self.id}"
