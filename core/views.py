import csv
import io
from django.http import JsonResponse, HttpResponse, HttpResponseBadRequest
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.mail import send_mail
from django.conf import settings
from .models import Enquiry, ServiceImage
from .forms import ContactForm, ServiceImageForm

# Public landing page (uses template with contact form)
def index(request):
    services = ServiceImage.objects.order_by('-created_at')[:12]
    return render(request, 'index.html', {'services': services, 'contact_form': ContactForm()})

# Contact form endpoint (accepts POST from form or JSON)
@require_http_methods(["POST"])
@csrf_exempt   # if you will use fetch without CSRF token (for production, change this!)
def contact_submit(request):
    # Accept application/json or form-encoded
    if request.content_type == 'application/json':
        import json
        try:
            data = json.loads(request.body.decode())
        except Exception:
            return HttpResponseBadRequest("Invalid JSON")
        form = ContactForm(data)
    else:
        form = ContactForm(request.POST)

    if form.is_valid():
        enq = form.save()
        # Optional: send email if EMAIL settings configured
        if getattr(settings, 'EMAIL_HOST', None):
            try:
                send_mail(
                    subject=f"New enquiry: {enq.name or 'Anonymous'}",
                    message=f"From: {enq.name}\nEmail: {enq.email}\n\n{enq.message}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[settings.DEFAULT_FROM_EMAIL],
                    fail_silently=True,
                )
            except Exception:
                pass
        return JsonResponse({'ok': True, 'id': enq.id})
    else:
        return JsonResponse({'ok': False, 'errors': form.errors}, status=400)


# ---------------- Admin API (require staff) ----------------
def staff_required(view_func):
    return user_passes_test(lambda u: u.is_active and u.is_staff)(view_func)

@staff_required
def api_enquiries(request):
    qs = Enquiry.objects.all().order_by('-created_at')
    data = []
    for e in qs:
        data.append({
            'id': e.id,
            'name': e.name,
            'email': e.email,
            'message': e.message,
            'created_at': e.created_at.isoformat(),
            'resolved': bool(e.resolved),
        })
    return JsonResponse(data, safe=False)

@staff_required
@require_http_methods(["POST"])
def api_enquiry_resolve(request, pk):
    e = get_object_or_404(Enquiry, pk=pk)
    # toggle or allow reopen via POST body
    e.resolved = True if not e.resolved else e.resolved  # default to mark resolved
    # If client sends JSON {"reopen": true}, reopen
    if request.content_type == 'application/json':
        import json
        try:
            body = json.loads(request.body.decode())
            if body.get('reopen'):
                e.resolved = False
        except Exception:
            pass
    e.save()
    return JsonResponse({'ok': True})

@staff_required
@require_http_methods(["DELETE"])
def api_enquiry_delete(request, pk):
    e = get_object_or_404(Enquiry, pk=pk)
    e.delete()
    return JsonResponse({'ok': True})

@staff_required
@require_http_methods(["POST"])
def api_clear_resolved(request):
    Enquiry.objects.filter(resolved=True).delete()
    return JsonResponse({'ok': True})

@staff_required
def api_enquiries_csv(request):
    qs = Enquiry.objects.all().order_by('-created_at')
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['id','name','email','message','created_at','resolved'])
    for e in qs:
        writer.writerow([e.id, e.name, e.email, e.message, e.created_at.isoformat(), int(e.resolved)])
    resp = HttpResponse(buffer.getvalue(), content_type='text/csv')
    resp['Content-Disposition'] = 'attachment; filename="enquiries.csv"'
    return resp

# Services gallery endpoints
@staff_required
def api_services(request):
    if request.method == 'GET':
        imgs = ServiceImage.objects.all().order_by('-created_at')
        data = [{'id': i.id, 'label': i.label, 'url': request.build_absolute_uri(i.image.url), 'created_at': i.created_at.isoformat()} for i in imgs]
        return JsonResponse(data, safe=False)
    elif request.method == 'POST':
        form = ServiceImageForm(request.POST, request.FILES)
        if form.is_valid():
            img = form.save()
            return JsonResponse({'ok': True, 'id': img.id, 'url': request.build_absolute_uri(img.image.url)})
        else:
            return JsonResponse({'ok': False, 'errors': form.errors}, status=400)

# Admin panel page (serves the admin_panel.html template)
@login_required
@user_passes_test(lambda u: u.is_staff)
def admin_panel(request):
    # Will render template that uses JS to call API endpoints above.
    # We pass csrf token via template context automatically with {% csrf_token %} in template.
    return render(request, 'admin_panel.html')
