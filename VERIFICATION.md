# Sticky Notes verification report

Verification date: 2 December 2026.

This portfolio copy retains the tested application behaviour. The test suite
includes saved-field and cancellation tests, with additional assertions for
list display, detail selection and unsupported methods.

## Portfolio-copy checks performed by Codex

Fresh checks ran from the portfolio copy on 2 December 2026, using the
existing separate test environment with pinned dependencies. Dependencies were
not reinstalled for this copy.

| Check | Observed result |
| --- | --- |
| `python -B manage.py test notes -v 2` | 23 passed in 0.030s; exit 0 |
| Django system checks during tests | No issues |
| `python -B -m flake8 manage.py sticky_notes notes` | No findings; exit 0 |

Tests used an isolated in-memory database, which the test runner destroyed.
No new browser walkthrough was performed against the portfolio copy; the
manual evidence below belongs to the earlier temporary project copy.

## Earlier temporary-copy checks performed by Codex

These checks ran in the temporary project copy using a separate test
environment with the pinned requirements installed.

| Check | Observed result |
| --- | --- |
| Django tests: test notes -v 2 | 23 passed in 0.026s; exit 0 |
| Django system checks during tests | No issues |
| Scoped Flake8: manage.py sticky_notes notes | No findings; exit 0 |
| Source comparison with supplied ZIP | Only notes/tests.py changed |
| Diagram inventory | Three PDFs and five SVG sources |

Django tests used an isolated in-memory database. These results do not
represent a new run against the permanent coursework copy.

## Permanent coursework copy: supplied evidence

A learner-supplied terminal screenshot confirms that the permanent coursework
copy ran 23 tests in 0.031 seconds with an OK result. Codex separately ran the
temporary copy's 23 tests successfully in 0.026 seconds.

- Pasted terminal output showed removal of the three approved cache
  directories without errors.
- The subsequent exclusion check returned no findings for .venv, venv,
  __pycache__, .pyc or __MACOSX.

## Guided manual checks

The walkthrough used the temporary Part 2 app on port 8001 and a separate
practice database. Evidence consisted of screenshots, learner confirmations
and pasted server output.

- Empty board and create form displayed.
- A note was created and displayed with its title and content.
- Reloading preserved the note.
- The board listed it and linked to its detail page.
- Editing displayed saved values and updated the existing note.
- A whitespace-only title produced a required-field error.
- The learner confirmed saved values remained after leaving the invalid form.
- Keep note returned to note 2 without deleting it.
- Confirmed deletion returned to the empty board.
- Opening deleted note 2 returned 404.

Cancellation was verified using note 2. The earlier note 1 sequence was
not treated as evidence of successful cancellation.

## Coverage and limitations

The 23 tests cover models, forms, list/detail pages, CRUD, validation,
missing records, HTML escaping, unsupported methods and CSRF.
Part 2 strengthens stored-field, multi-note list, detail-selection,
cancellation and unchanged-data assertions.

Part 1 documentation records earlier migration, static collection,
dependency, diagram-rendering, responsive and keyboard checks. Those
checks were not all repeated for Part 2 and are not claimed as fresh results.

The guided browser walkthrough used the temporary copy. It was not a
physical-device test, complete accessibility audit or public deployment test.
