import os
from django.conf import settings
from django.core.exceptions import ValidationError
def validate_attachment(fileobj):
    max_bytes = getattr(settings, 'MAX_UPLOAD_BYTES', 512000)
    if fileobj.size > max_bytes:
        raise ValidationError(f'File too large. Max {(max_bytes//1024)} KB allowed.')
    _, ext = os.path.splitext(fileobj.name.lower())
    if ext not in getattr(settings,'ALLOWED_ATTACHMENT_EXTS',['.pdf','.jpg','.jpeg']):
        raise ValidationError('Only PDF and JPEG files are allowed.')
