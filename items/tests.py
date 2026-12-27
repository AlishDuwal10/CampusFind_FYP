import io
import shutil
import tempfile
from datetime import date, timedelta

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Category, Item

TEMP_MEDIA = tempfile.mkdtemp()


def make_photo(name='photo.png', fmt='PNG'):
    buffer = io.BytesIO()
    Image.new('RGB', (40, 30), 'black').save(buffer, fmt)
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')


def valid_data(**changes):
    data = {
        'report_type': 'found',
        'title': 'Dark sports bag',
        'description': 'Dark bag with a red sticker',
        'colour': 'black',
        'campus_zone': 'library',
        'location': 'Near the entrance',
        'date_happened': date.today().isoformat(),
        'private_evidence': 'Red football sticker inside the front pocket',
    }
    data.update(changes)
    return data


@override_settings(MEDIA_ROOT=TEMP_MEDIA)
class ReportItemTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.user = User.objects.create_user('alish', password='pass12345')
        self.client.login(username='alish', password='pass12345')
        self.url = reverse('report_item')

    def test_login_is_required(self):
        self.client.logout()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response['Location'])

    def test_form_page_loads_and_preselects_type(self):
        response = self.client.get(self.url, {'type': 'found'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['values']['report_type'], 'found')

    def test_valid_report_is_saved_and_redirects_to_detail(self):
        response = self.client.post(self.url, valid_data())
        item = Item.objects.get()
        self.assertRedirects(response, reverse('item_detail', args=[item.pk]))
        self.assertEqual(item.reported_by, self.user)
        self.assertEqual(item.campus_zone, 'library')

    def test_valid_report_with_photo(self):
        category = Category.objects.create(name='Bags')
        data = valid_data(category=str(category.pk), image=make_photo())
        self.client.post(self.url, data)
        item = Item.objects.get()
        self.assertTrue(item.image)
        self.assertEqual(item.category, category)

    def test_missing_title_is_rejected(self):
        response = self.client.post(self.url, valid_data(title=''))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Item.objects.count(), 0)
        self.assertIn('Please give the item a title.', response.context['errors'])
        self.assertEqual(response.context['values']['location'], 'Near the entrance')

    def test_invalid_colour_and_zone_are_rejected(self):
        response = self.client.post(self.url, valid_data(colour='purple', campus_zone='moon'))
        self.assertEqual(Item.objects.count(), 0)
        self.assertEqual(len(response.context['errors']), 2)

    def test_future_date_is_rejected(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        response = self.client.post(self.url, valid_data(date_happened=tomorrow))
        self.assertEqual(Item.objects.count(), 0)
        self.assertIn('The date cannot be in the future.', response.context['errors'])

    def test_unknown_category_is_rejected(self):
        response = self.client.post(self.url, valid_data(category='9999'))
        self.assertEqual(Item.objects.count(), 0)
        self.assertIn('Please choose a category from the list.', response.context['errors'])

    def test_file_that_is_not_an_image_is_rejected(self):
        fake = SimpleUploadedFile('notes.png', b'this is not an image', content_type='image/png')
        response = self.client.post(self.url, valid_data(image=fake))
        self.assertEqual(Item.objects.count(), 0)
        self.assertIn('That file is not a valid image.', response.context['errors'])

    def test_gif_is_rejected(self):
        gif = make_photo('animation.gif', 'GIF')
        response = self.client.post(self.url, valid_data(image=gif))
        self.assertEqual(Item.objects.count(), 0)
        self.assertIn('Please upload a JPG, PNG or WebP photo.', response.context['errors'])

    def test_private_evidence_is_kept_for_found_items_only(self):
        self.client.post(self.url, valid_data(report_type='found'))
        self.client.post(self.url, valid_data(report_type='lost', title='Black Nike backpack'))
        self.assertTrue(Item.objects.get(report_type='found').private_evidence)
        self.assertEqual(Item.objects.get(report_type='lost').private_evidence, '')


class ItemDetailTests(TestCase):
    SECRET = 'Red football sticker inside the front pocket'

    def setUp(self):
        self.owner = User.objects.create_user('owner', password='pass12345')
        self.other = User.objects.create_user('other', password='pass12345')
        self.item = Item.objects.create(
            title='Dark sports bag', description='Dark bag', report_type='found',
            colour='black', campus_zone='library', location='Near the entrance',
            date_happened=date.today(), private_evidence=self.SECRET,
            reported_by=self.owner,
        )
        self.url = reverse('item_detail', args=[self.item.pk])

    def test_detail_page_is_public(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Dark sports bag')

    def test_private_evidence_is_hidden_from_visitors(self):
        self.assertNotContains(self.client.get(self.url), self.SECRET)

    def test_private_evidence_is_hidden_from_other_users(self):
        self.client.login(username='other', password='pass12345')
        self.assertNotContains(self.client.get(self.url), self.SECRET)

    def test_private_evidence_is_hidden_from_the_owner_too(self):
        self.client.login(username='owner', password='pass12345')
        self.assertNotContains(self.client.get(self.url), self.SECRET)

    def test_owner_sees_you_and_others_see_a_student(self):
        self.assertContains(self.client.get(self.url), 'A student')
        self.client.login(username='owner', password='pass12345')
        self.assertContains(self.client.get(self.url), 'This is your report')

    def test_missing_item_gives_404(self):
        self.assertEqual(self.client.get(reverse('item_detail', args=[9999])).status_code, 404)