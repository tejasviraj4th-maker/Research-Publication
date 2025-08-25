from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q
from django.conf import settings
from django.contrib import messages
from .models import Publication, Staff, PublicationAttachment
from .forms import PublicationForm, PublicationEditForm, AuthorFormSet, AttachmentForm
from .utils import group_required

def home(request):
    return render(request, 'publications/home.html')

@login_required
def my_publications(request):
    staff = getattr(request.user, 'staff_profile', None)
    if not staff:
        raise Http404('No staff profile linked to your account.')
    qs = Publication.objects.filter(staff=staff).order_by('-published_date')
    q = request.GET.get('q','').strip()
    if q:
        qs = qs.filter(Q(publication_title__icontains=q) | Q(DOI__icontains=q) | Q(journal__icontains=q))
    pubs = Paginator(qs, 10).get_page(request.GET.get('page'))
    return render(request, 'publications/my_list.html', {'pubs':pubs,'q':q})

@login_required
@group_required('RESEARCH_COORDINATOR')
def all_publications(request):
    qs = Publication.objects.select_related('staff').order_by('-published_date')
    q = request.GET.get('q','').strip()
    staff_id = request.GET.get('staff_id','').strip()
    quartile = request.GET.get('quartile','').strip()
    if q:
        qs = qs.filter(Q(publication_title__icontains=q) | Q(DOI__icontains=q) | Q(journal__icontains=q))
    if staff_id:
        qs = qs.filter(staff__staff_id__icontains=staff_id)
    if quartile:
        qs = qs.filter(quartile=quartile)
    pubs = Paginator(qs, 20).get_page(request.GET.get('page'))
    return render(request, 'publications/all_list.html', {'pubs':pubs,'q':q,'staff_id':staff_id,'quartile':quartile})

@login_required
def view_publication(request, pk):
    pub = get_object_or_404(Publication, pk=pk)
    staff = getattr(request.user, 'staff_profile', None)
    if staff and pub.staff != staff and not request.user.groups.filter(name='RESEARCH_COORDINATOR').exists():
        raise Http404('Not found')
    return render(request, 'publications/view.html', {'pub':pub})

@login_required
def add_publication(request):
    staff = getattr(request.user, 'staff_profile', None)
    if not staff:
        raise Http404('No staff profile linked to your account.')
    
    if request.method == 'POST':
        form = PublicationForm(request.POST)
        formset = AuthorFormSet(request.POST, prefix='authors')
        aform = AttachmentForm(request.POST, request.FILES, prefix='att')
        
        if form.is_valid() and formset.is_valid():
            pub = form.save(commit=False)
            pub.staff = staff
            pub.save()
            
            formset.instance = pub
            formset.save()
            
            if aform.is_valid() and aform.cleaned_data.get('file'):
                att = aform.save(commit=False)
                att.publication = pub
                att.save()
            
            messages.success(request, 'Publication added successfully!')
            return redirect('publications:view_publication', pk=pub.pk)
    else:
        form = PublicationForm()
        formset = AuthorFormSet(prefix='authors')
        aform = AttachmentForm(prefix='att')
    
    return render(request, 'publications/add.html', {
        'form': form, 
        'formset': formset, 
        'aform': aform,
        'max_kb': settings.MAX_UPLOAD_BYTES//1024
    })

@login_required
def edit_publication(request, pk):
    pub = get_object_or_404(Publication, pk=pk)
    staff = getattr(request.user, 'staff_profile', None)
    if not staff or pub.staff != staff:
        raise Http404('Not found')
    if request.method == 'POST':
        form = PublicationEditForm(request.POST, instance=pub)
        formset = AuthorFormSet(request.POST, instance=pub, prefix='authors')
        aform = AttachmentForm(request.POST, request.FILES, prefix='att')
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            if aform.is_valid() and aform.cleaned_data.get('file'):
                att = aform.save(commit=False)
                att.publication = pub
                att.save()
            messages.success(request, 'Publication updated successfully!')
            return redirect('publications:view_publication', pk=pub.pk)
    else:
        form = PublicationEditForm(instance=pub)
        formset = AuthorFormSet(instance=pub, prefix='authors')
        aform = AttachmentForm(prefix='att')
    return render(request, 'publications/edit.html', {'pub':pub,'form':form,'formset':formset,'aform':aform, 'max_kb': settings.MAX_UPLOAD_BYTES//1024})

@login_required
def delete_publication(request, pk):
    pub = get_object_or_404(Publication, pk=pk)
    staff = getattr(request.user, 'staff_profile', None)
    
    # Allow staff to delete their own publications or research coordinators to delete any
    if not staff or (pub.staff != staff and not request.user.groups.filter(name='RESEARCH_COORDINATOR').exists()):
        raise Http404('Not found')
    
    if request.method == 'POST':
        # Delete associated files
        for attachment in pub.attachments.all():
            attachment.file.delete(save=False)
        
        pub.delete()
        messages.success(request, 'Publication deleted successfully!')
        return redirect('publications:my_publications')
    
    return render(request, 'publications/delete.html', {'pub': pub})

@login_required
def delete_attachment(request, pk):
    att = get_object_or_404(PublicationAttachment, pk=pk)
    if att.publication.staff != getattr(request.user, 'staff_profile', None):
        raise Http404()
    att.file.delete(save=False)
    att.delete()
    return redirect('publications:edit_publication', pk=att.publication.pk)

@login_required
@group_required('RESEARCH_COORDINATOR')
def export_report(request):
    fmt = request.GET.get('format','xlsx').lower()
    qs = Publication.objects.select_related('staff').order_by('-published_date')
    quartile = request.GET.get('quartile')
    if quartile:
        qs = qs.filter(quartile=quartile)
    headers = ['Staff ID','Staff Name','Title','Journal','DOI','Published Date','Quartile','WOS','Scopus','SCI','SCIE']
    rows = [(
        p.staff.staff_id, f"{p.staff.first_name} {p.staff.last_name}".strip(),
        p.publication_title, p.journal, p.DOI, p.published_date.strftime('%Y-%m-%d'),
        p.quartile or '', int(p.is_indexed_in_WOS), int(p.is_indexed_in_scopus), int(p.is_indexed_in_SCI), int(p.is_indexed_in_SCIE)
    ) for p in qs]

    if fmt == 'xlsx':
        from openpyxl import Workbook
        from io import BytesIO
        wb = Workbook(); ws = wb.active
        ws.append(headers)
        for r in rows: ws.append(r)
        bio = BytesIO(); wb.save(bio); bio.seek(0)
        resp = HttpResponse(bio.read(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        resp['Content-Disposition'] = 'attachment; filename="publications.xlsx"'
        return resp
    elif fmt == 'pdf':
        from io import BytesIO
        from xhtml2pdf import pisa
        html = render(request, 'publications/report_pdf.html', {'headers':headers,'rows':rows}).content.decode('utf-8')
        bio = BytesIO(); pisa.CreatePDF(src=html, dest=bio)
        resp = HttpResponse(bio.getvalue(), content_type='application/pdf')
        resp['Content-Disposition'] = 'attachment; filename="publications.pdf"'
        return resp
    else:
        return HttpResponse('Unsupported format', status=400)
