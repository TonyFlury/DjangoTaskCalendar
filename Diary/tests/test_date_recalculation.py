"""Explicit rescheduling is previewed, scoped, atomic and separate from lateness."""
from dataclasses import replace
from datetime import date

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, override_settings
from django.urls import reverse

from Diary.api import DiaryAPI
from Diary.models import CalendarEntry
from Diary.tests.test_task_creation import TaskCreationFixtures
from Diary.tests import test_task_relative_dates as relative_tests


@override_settings(DIARY_MANAGER='Planners', DIARY_USER='Participants', DIARY_TASK_OWNER_ROLES=('Helpers',),
                   ROOT_URLCONF='Diary.tests.test_task_editing')
class DateRecalculationTests(TaskCreationFixtures, TestCase):
    relative_template = relative_tests.TaskRelativeDateTests.relative_template
    create_relative = relative_tests.TaskRelativeDateTests.create_relative
    dates = relative_tests.TaskRelativeDateTests.dates

    def setUp(self):
        super().setUp()
        self.relative_template()
        self.diary = self.create_relative()
        self.values = dict(entry_key=self.root.entry_key, due_date=date(2027, 7, 1), expected_revision=0)

    def test_preview_no_writes_and_ordered_signed_offsets_on_confirm(self):
        before = self.dates(self.diary)
        plan = self.diary.preview_due_date_change(**self.values)
        self.assertEqual(self.dates(self.diary), before)
        self.assertEqual(len(plan['changes']), 4)
        self.assertEqual((plan['diary_key'], plan['entry_key']), (self.diary.key, self.root.entry_key))
        self.assertTrue(all(change['diary_key'] == self.diary.key for change in plan['changes']))
        with self.captureOnCommitCallbacks(execute=True) as events:
            self.diary.update_due_date(**self.values, expected_recalculation=plan['confirmation_token'])
        self.assertEqual(events, [])
        after = self.dates(self.diary)
        self.assertEqual(after[self.review.entry_key], date(2027, 7, 4))
        self.assertEqual(after[self.submit.entry_key], date(2027, 7, 6))
        self.assertEqual(after[self.before.entry_key], date(2027, 7, 2))
        self.assertEqual(after[self.zero.entry_key], date(2027, 7, 1))
        self.assertTrue(all(row.revision == 1 for row in CalendarEntry.objects.filter(calendar_id=self.diary.key)))

    def test_completed_and_explicit_override_boundaries(self):
        CalendarEntry.objects.filter(calendar_id=self.diary.key, entry_key=self.review.entry_key).update(due_date_override=date(2027, 8, 1))
        self.diary.complete(entry_key=self.zero.entry_key, expected_revision=0)
        before = self.dates(self.diary)
        plan = self.diary.preview_due_date_change(**self.values)
        self.assertEqual(len(plan['skipped']), 2)
        self.diary.update_due_date(**self.values, expected_recalculation=plan['confirmation_token'])
        after = self.dates(self.diary)
        for key in (self.review.entry_key, self.submit.entry_key, self.before.entry_key, self.zero.entry_key):
            self.assertEqual(after[key], before[key])

    def test_stale_child_revision_and_forged_token_reject_all_writes(self):
        plan = self.diary.preview_due_date_change(**self.values)
        CalendarEntry.objects.filter(calendar_id=self.diary.key, entry_key=self.review.entry_key).update(revision=1)
        before = self.dates(self.diary)
        for token in (plan['confirmation_token'], 'forged'):
            with self.assertRaises(ValidationError):
                self.diary.update_due_date(**self.values, expected_recalculation=token)
            self.assertEqual(self.dates(self.diary), before)

    def test_direct_api_cascades_but_lateness_and_other_diaries_do_not(self):
        other = self.create_relative(event_ref='relative:other')
        other_before = self.dates(other)
        self.diary.active_tasks(today=date(2030, 1, 1))
        self.assertEqual(self.dates(self.diary), other_before)
        self.diary.update_due_date(**self.values)
        self.assertEqual(self.dates(other), other_before)
        self.assertNotEqual(self.dates(self.diary), other_before)

    def test_popup_preview_confirm_and_cancel_use_existing_host_route(self):
        self.client.force_login(self.manager)
        with override_settings(EDIT_TEST_KEYS=(self.diary.key,)):
            url = reverse('host-detail-selected', kwargs={'diary_key': self.diary.key, 'entry_key': self.root.entry_key})
            page = self.client.get(url)
            payload = {'diary_target': page.context['diary_target'],
                       'action': 'save_date', 'due_date': '2027-07-01', 'revision': 0}
            before = self.dates(self.diary)
            preview = self.client.post(url, payload)
            self.assertEqual(preview.status_code, 200)
            self.assertContains(preview, 'Confirm dependent date recalculation')
            self.assertEqual(self.dates(self.diary), before)
            cancelled = self.client.post(url, {**payload, 'action': 'cancel_date'})
            self.assertEqual(cancelled.status_code, 200)
            self.assertEqual(self.dates(self.diary), before)
            saved = self.client.post(url, {**payload, 'date_recalculation_token': preview.context['date_recalculation']['confirmation_token']})
            self.assertEqual(saved.status_code, 302)
            self.assertEqual(self.dates(self.diary)[self.review.entry_key], date(2027, 7, 4))

    def test_invalid_calendar_range_rejects_entire_edit(self):
        before = self.dates(self.diary)
        with self.assertRaises(ValidationError):
            self.diary.update_due_date(**{**self.values, 'due_date': date.max})
        self.assertEqual(self.dates(self.diary), before)

    def test_blocked_template_source_does_not_cascade(self):
        from Diary.tests.legacy_dependencies import seed_legacy_dependencies
        seed_legacy_dependencies(self.diary.key, ((self.root.entry_key, (self.zero.entry_key,)),))
        before = self.dates(self.diary)
        self.assertEqual(self.diary.preview_due_date_change(**self.values)['changes'], [])
        self.diary.update_due_date(**self.values)
        self.assertEqual(self.dates(self.diary)[self.review.entry_key], before[self.review.entry_key])

    def test_person_cannot_preview_template_rescheduling(self):
        actor = replace(self.actor, reference=f'user:{self.user.pk}', groups=frozenset({'Participants'}),
                        calendar_keys=frozenset({self.diary.key}))
        with self.assertRaises(PermissionDenied):
            DiaryAPI(actor=actor).diary(key=self.diary.key).preview_due_date_change(**self.values)

    def test_failure_during_dependent_save_rolls_back_source_and_chain(self):
        from unittest.mock import patch
        original_save = CalendarEntry.save
        before = list(CalendarEntry.objects.filter(calendar_id=self.diary.key).order_by('pk').values())
        def save(item, *args, **kwargs):
            if item.entry_key == self.submit.entry_key:
                raise ValidationError('Dependent save rejected.')
            return original_save(item, *args, **kwargs)
        with patch.object(CalendarEntry, 'save', save), self.assertRaises(ValidationError):
            self.diary.update_due_date(**self.values)
        self.assertEqual(list(CalendarEntry.objects.filter(calendar_id=self.diary.key).order_by('pk').values()), before)
