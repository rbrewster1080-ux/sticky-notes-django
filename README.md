# Sticky Notes — Django

A local Django application for creating, listing, viewing, editing and deleting
notes. Notes have a required title of up to 255 characters and required content,
and appear newest first.

Includes 23 automated tests covering CRUD, validation, saved data, deletion
cancellation, missing records, HTML escaping, unsupported methods and CSRF
protection. UML use case, class and sequence diagrams are included.

Uses SQLite and local development settings. No login is required; public
deployment configuration is outside this project's scope.

## Set up on macOS

Open a terminal in the folder containing this README and `manage.py`.
Use a compatible Python release and install the pinned requirements.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py runserver
```

Open http://127.0.0.1:8000/ in a browser. Stop the server with Control+C.
Use `deactivate` when finished with the environment. For a later session,
activate `.venv` again before running commands.

- `venv` creates an isolated place for this project's dependencies.
- Installing requirements reproduces the versions recorded by `pip freeze`.
  Flake8 is a development dependency, not part of Django's request handling.
- `migrate` applies the included migration history and creates the local database.
- `collectstatic` copies original static assets into `staticfiles/`; it does not
  replace the source CSS. With DEBUG enabled, `runserver` finds app static files
  automatically. Production serving would need separate configuration.
- `runserver` starts the local development server, not a public deployment.

Do not run migrations against an existing database you have not reviewed.
By default this project creates `db.sqlite3` next to `manage.py`. To use a fresh
alternative database, set `NOTES_DB_PATH` to a new path before commands, e.g.:

```sh
export NOTES_DB_PATH="$PWD/sticky_notes_practice.sqlite3"
python manage.py migrate
python manage.py runserver
```

Use the same variable in later sessions to reopen that practice database.
Local databases are excluded from the submission. The settings contain a clearly labelled
local development secret and DEBUG=True; the application is not production-ready.
`DJANGO_SECRET_KEY` can override the local secret through the environment.

## Checks and tests

Run from the project folder with the environment active:

```sh
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python -B manage.py test notes -v 2
python -B -m flake8 manage.py sticky_notes notes
python manage.py collectstatic --noinput
```

`check` catches Django configuration problems. The dry-run command detects model
changes that lack migrations without writing a migration. `migrate --check`
checks whether the selected database has unapplied migrations; run `migrate`
first on a fresh installation. Flake8 checks Python style, including migrations.
The tests use Django's unittest-based `TestCase` and an isolated in-memory SQLite
database, created and destroyed by the test runner. They do not reuse your note
database. Each test gets a fresh sample note from `setUp`.

Tests follow Arrange–Act–Assert: arrange a note or form input, act by sending a
request, then assert the exact response and database state. For example,
`test_update_keeps_id_and_other_notes` checks the new title/content, redirect,
record count, and that the other note is unchanged. CSRF tests explicitly enable
CSRF enforcement because Django's normal test client disables it by default.

The suite tests saved title/content and cancellation of deletion, alongside
populated-list, detail-page and unsupported-method behaviour. These tests
check stored data, multiple-note display and ordering, selection of the correct
note, cancellation without deletion, and rejection of PUT requests without
changing saved fields.

## Walkthrough you can demonstrate

1. Open the home page. An empty board invites you to create a note.
2. Choose **Create a note**. Enter `Study Django` and `Trace one request today.`
3. Choose **Save note**. The detail page displays your saved text.
4. Choose **All notes**, then **Open note**. Refresh: the note remains saved.
5. Choose **Edit note**. Change the content to `Practice forms and validation.`
   Save and confirm the updated text. The same note ID remains in the URL.
6. Try saving whitespace as a title. The form displays an error; the stored note
   remains unchanged. Browser validation also prevents completely empty fields.
7. Choose **Delete note**, then **Keep note**. The note still exists.
8. Choose **Delete note** again, then **Yes, delete note**. The list returns and
   the note is gone. Opening the confirmation page alone never deletes anything.
9. Resize the browser and use Tab/Shift+Tab to navigate. Focus outlines indicate
   which link or control will respond to Enter.

## How the files work together

- `manage.py`: command-line entry point for Django management commands.
- `sticky_notes/settings.py`: app registration, middleware, SQLite, templates,
  and static-file configuration. `urls.py` includes the app's routes.
- `notes/models.py`: `Note` defines database fields. Django ORM provides queries,
  inserts, updates, and deletes without writing SQL in the views.
- `notes/migrations/0001_initial.py`: reproducible instructions to create Note's
  table. Keep migration source files even though the database is excluded.
- `notes/forms.py`: `NoteForm` connects title/content inputs to Note, strips
  surrounding whitespace, and checks required fields and title length.
- `notes/views.py`: five functions coordinate requests, forms, queries, and HTML.
- `notes/urls.py`: names and paths used by views and templates.
- `notes/templates/notes/`: all pages extend `base.html`, sharing navigation,
  stylesheet and footer. Form errors and escaped user text are rendered safely.
- `notes/static/notes/styles.css`: original responsive styling and focus outlines.
- `notes/tests.py`: 23 repeatable tests for behaviour and safety boundaries.
- `diagrams/`: rendered PDFs and editable SVG sources (not native draw.io files).

A request travels through URL routing and middleware to a view. The view uses
NoteForm to validate submitted values and Note to access the database. It then
renders a template or returns a redirect. The browser follows redirects with a
new GET request. Model = data; View = request handling; Template = presentation.
A valid POST changes data; GET displays information. CSRF middleware validates
form tokens before accepting state-changing requests.

| URL | View | Behaviour |
| --- | --- | --- |
| `/` | note_list | GET list or empty state |
| `/notes/new/` | note_create | GET form; POST validate and create |
| `/notes/<id>/` | note_detail | GET one note |
| `/notes/<id>/edit/` | note_update | GET existing values; POST update |
| `/notes/<id>/delete/` | note_delete | GET confirmation; POST deletion |

Unknown note IDs return 404. Unsupported methods return 405. Failed CSRF checks
return 403. Invalid form input returns the form with errors and no saved changes.
The built-in admin route is available. An administrator account is not required
to manage notes and is not included in the package.

## Design diagrams

The use case diagram maps the user's five actions to CRUD. The sequence PDF has
three pages for reads, creating/editing, and deletion. The class diagram shows
Note and NoteForm inheritance and the dependency of the views module on them.
SVG sources can be edited in a vector editor; there are no native draw.io files.

## Project contents and verification

The repository includes the Django project and app, initial migration, templates,
CSS, 23 tests, pinned dependencies, configuration and design diagrams. Local
environments, Python caches, databases and collected static output are excluded.

See VERIFICATION.md for automated results, the guided manual walkthrough and
limitations. These development checks do not establish production readiness.

Official implementation references:
- https://docs.djangoproject.com/en/5.2/topics/forms/modelforms/
- https://docs.djangoproject.com/en/5.2/topics/testing/overview/
- https://docs.djangoproject.com/en/5.2/howto/static-files/
- https://docs.djangoproject.com/en/5.2/ref/csrf/
- https://docs.djangoproject.com/en/5.2/releases/5.2.8/
