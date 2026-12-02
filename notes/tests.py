from django.core.exceptions import ValidationError
from django.test import Client, TestCase
from django.urls import reverse

from .forms import NoteForm
from .models import Note


class NoteTests(TestCase):
    """Django gives each test clean, isolated database state."""

    def setUp(self):
        self.note = Note.objects.create(title='Study', content='Read Django')

    def url(self, action):
        return reverse('notes:' + action, args=[self.note.pk])

    def test_model_string(self):
        self.assertEqual(str(self.note), 'Study')

    def test_model_persists_title_and_content(self):
        saved = Note.objects.get(pk=self.note.pk)
        self.assertEqual(saved.title, 'Study')
        self.assertEqual(saved.content, 'Read Django')

    def test_model_title_limit(self):
        self.note.title = 'x' * 256
        with self.assertRaises(ValidationError):
            self.note.full_clean()

    def test_valid_form_trims_input(self):
        form = NoteForm(data={'title': ' Idea ', 'content': ' Remember '})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data['title'], 'Idea')
        self.assertEqual(form.cleaned_data['content'], 'Remember')

    def test_form_rejects_empty_or_whitespace(self):
        for field in ['title', 'content']:
            for value in ['', '   ', '\n\t']:
                with self.subTest(field=field, value=value):
                    data = {'title': 'Title', 'content': 'Content'}
                    data[field] = value
                    form = NoteForm(data=data)
                    self.assertFalse(form.is_valid())
                    self.assertIn(field, form.errors)

    def test_title_boundary(self):
        for length, valid in [(255, True), (256, False)]:
            with self.subTest(length=length):
                form = NoteForm(data={'title': 'x' * length, 'content': 'ok'})
                self.assertEqual(form.is_valid(), valid)

    def test_list_uses_base_and_css(self):
        other = Note.objects.create(title='Shopping', content='Buy milk')
        response = self.client.get(reverse('notes:list'))
        self.assertContains(response, 'Study')
        self.assertContains(response, 'Read Django')
        self.assertContains(response, 'Shopping')
        self.assertContains(response, 'Buy milk')
        self.assertQuerySetEqual(
            response.context['notes'],
            [other.pk, self.note.pk], transform=lambda note: note.pk,
        )
        self.assertContains(response, '/static/notes/styles.css')
        self.assertTemplateUsed(response, 'notes/base.html')

    def test_empty_list(self):
        self.note.delete()
        response = self.client.get(reverse('notes:list'))
        self.assertContains(response, 'Your board is ready.')

    def test_detail(self):
        Note.objects.create(title='Other', content='Different note')
        response = self.client.get(self.url('detail'))
        self.assertEqual(response.context['note'].pk, self.note.pk)
        self.assertContains(response, 'Study')
        self.assertContains(response, 'Read Django')

    def test_html_is_escaped(self):
        self.note.content = '<script>alert(1)</script>'
        self.note.save()
        response = self.client.get(self.url('detail'))
        self.assertContains(response, '&lt;script&gt;')
        self.assertNotContains(response, '<script>')

    def test_create_form_get_does_not_save(self):
        response = self.client.get(reverse('notes:create'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Note.objects.count(), 1)

    def test_create(self):
        # Arrange input, Act by posting it, Assert saved values and redirect.
        data = {'title': 'Plan', 'content': 'Practice CRUD'}
        response = self.client.post(reverse('notes:create'), data)
        created = Note.objects.get(title='Plan')
        self.assertEqual(created.content, 'Practice CRUD')
        self.assertEqual(Note.objects.count(), 2)
        self.assertRedirects(
            response, reverse('notes:detail', args=[created.pk]),
        )

    def test_invalid_create_does_not_save(self):
        response = self.client.post(reverse('notes:create'), {
            'title': ' ', 'content': 'Something',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response.context['form'], 'title',
                             'This field is required.')
        self.assertEqual(Note.objects.count(), 1)

    def test_edit_form_is_prefilled(self):
        response = self.client.get(self.url('update'))
        self.assertContains(response, 'Read Django')
        self.assertEqual(response.context['form'].instance.pk, self.note.pk)

    def test_update_keeps_id_and_other_notes(self):
        other = Note.objects.create(title='Other', content='Unchanged')
        response = self.client.post(self.url('update'), {
            'title': 'Updated', 'content': 'New content',
        })
        self.note.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(self.note.title, 'Updated')
        self.assertEqual(self.note.content, 'New content')
        self.assertEqual(other.content, 'Unchanged')
        self.assertEqual(Note.objects.count(), 2)
        self.assertRedirects(response, self.url('detail'))

    def test_invalid_update_preserves_data(self):
        response = self.client.post(self.url('update'), {
            'title': 'Changed', 'content': '',
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn('content', response.context['form'].errors)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Study')
        self.assertEqual(self.note.content, 'Read Django')

    def test_delete_get_only_confirms(self):
        response = self.client.get(self.url('delete'))
        self.assertContains(response, 'Yes, delete note')
        self.assertTrue(Note.objects.filter(pk=self.note.pk).exists())

    def test_cancel_delete_keeps_note(self):
        confirmation = self.client.get(self.url('delete'))
        detail_url = self.url('detail')
        self.assertContains(
            confirmation,
            f'<a href="{detail_url}">Keep note</a>',
            html=True,
        )
        response = self.client.get(detail_url)
        self.assertContains(response, 'Study')
        self.assertContains(response, 'Read Django')
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Study')
        self.assertEqual(self.note.content, 'Read Django')
        self.assertEqual(Note.objects.count(), 1)

    def test_delete_post_removes_only_target(self):
        other = Note.objects.create(title='Keep', content='Keep me')
        response = self.client.post(self.url('delete'))
        self.assertRedirects(response, reverse('notes:list'))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())
        self.assertTrue(Note.objects.filter(pk=other.pk).exists())

    def test_missing_note(self):
        for action in ['detail', 'update', 'delete']:
            with self.subTest(action=action):
                url = reverse('notes:' + action, args=[99999])
                self.assertEqual(self.client.get(url).status_code, 404)
                if action != 'detail':
                    self.assertEqual(self.client.post(url).status_code, 404)

    def test_wrong_methods_do_not_change_data(self):
        urls = [
            reverse('notes:list'),
            reverse('notes:create'),
            self.url('detail'),
            self.url('update'),
            self.url('delete'),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = self.client.put(url)
                self.assertEqual(response.status_code, 405)
                self.note.refresh_from_db()
                self.assertEqual(self.note.title, 'Study')
                self.assertEqual(self.note.content, 'Read Django')
        self.assertEqual(Note.objects.count(), 1)

    def test_post_without_csrf_is_rejected(self):
        client = Client(enforce_csrf_checks=True)
        urls = [
            reverse('notes:create'), self.url('update'), self.url('delete'),
        ]
        for url in urls:
            with self.subTest(url=url):
                response = client.post(url, {'title': 'X', 'content': 'Y'})
                self.assertEqual(response.status_code, 403)
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Study')
        self.assertEqual(Note.objects.count(), 1)

    def test_delete_with_csrf_succeeds(self):
        client = Client(enforce_csrf_checks=True)
        client.get(self.url('delete'))
        token = client.cookies['csrftoken'].value
        response = client.post(self.url('delete'), {
            'csrfmiddlewaretoken': token,
        })
        self.assertRedirects(response, reverse('notes:list'))
        self.assertEqual(Note.objects.count(), 0)
