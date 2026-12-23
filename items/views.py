from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from PIL import Image

from .models import Category, Item

MAX_PHOTO_MB = 5


def home(request):
    recent_items = Item.objects.filter(status='open').order_by('-created_at')[:6]
    return render(request, 'home.html', {'recent_items': recent_items})


def check_photo(photo):
    """Return an error message if the photo is not acceptable, otherwise None."""
    if photo.size > MAX_PHOTO_MB * 1024 * 1024:
        return f'The photo is too big. Please use one under {MAX_PHOTO_MB} MB.'
    try:
        picture = Image.open(photo)
        picture.verify()
        picture_format = picture.format
    except Exception:
        return 'That file is not a valid image.'
    finally:
        photo.seek(0)
    if picture_format not in ('JPEG', 'PNG', 'WEBP'):
        return 'Please upload a JPG, PNG or WebP photo.'
    return None


@login_required
def report_item(request):
    errors = []
    values = {'report_type': request.GET.get('type', 'lost')}

    if request.method == 'POST':
        values = request.POST.dict()
        report_type = values.get('report_type', '')
        title = values.get('title', '').strip()
        description = values.get('description', '').strip()
        colour = values.get('colour', '')
        zone = values.get('campus_zone', '')
        location = values.get('location', '').strip()
        category_id = values.get('category', '')
        evidence = values.get('private_evidence', '').strip()
        photo = request.FILES.get('image')

        if report_type not in ('lost', 'found'):
            errors.append('Please say whether you lost or found the item.')
        if not title:
            errors.append('Please give the item a title.')
        if not description:
            errors.append('Please describe the item.')
        if colour not in Item.Colour.values:
            errors.append('Please choose a colour.')
        if zone not in Item.Zone.values:
            errors.append('Please choose a campus zone.')
        if not location:
            errors.append('Please say where exactly it happened.')

        category = None
        if category_id:
            category = Category.objects.filter(pk=category_id).first()
            if category is None:
                errors.append('Please choose a category from the list.')

        when = None
        try:
            when = date.fromisoformat(values.get('date_happened', ''))
            if when > date.today():
                errors.append('The date cannot be in the future.')
        except ValueError:
            errors.append('Please enter a valid date.')

        if photo:
            photo_error = check_photo(photo)
            if photo_error:
                errors.append(photo_error)

        if not errors:
            item = Item.objects.create(
                title=title,
                description=description,
                report_type=report_type,
                category=category,
                colour=colour,
                campus_zone=zone,
                location=location,
                date_happened=when,
                image=photo if photo else '',
                private_evidence=evidence if report_type == 'found' else '',
                reported_by=request.user,
            )
            messages.success(request, 'Your report has been saved.')
            return redirect('item_detail', pk=item.pk)

    context = {
        'errors': errors,
        'values': values,
        'categories': Category.objects.all(),
        'colours': Item.Colour.choices,
        'zones': Item.Zone.choices,
        'today': date.today().isoformat(),
    }
    return render(request, 'report_item.html', context)


def item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)
    is_owner = request.user.is_authenticated and item.reported_by_id == request.user.id
    return render(request, 'item_detail.html', {'item': item, 'is_owner': is_owner})