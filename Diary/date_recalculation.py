"""Preview and apply explicit manager rescheduling without following lateness."""
import hashlib
import json
from collections import defaultdict, deque

from django.core import signing
from django.core.exceptions import ValidationError

from .choices import DateKind
from .date_rules import task_relative_date

SALT = 'Diary.date-recalculation.v1'


def date_change_plan(instance, calendar, entry, due_date):
    """Read one diary graph; manual overrides and completed records stop propagation."""
    from .api import _allowed
    result = {'diary_key': instance.key, 'entry_key': entry.entry_key, 'old_date': entry.due_date, 'new_date': due_date, 'changes': [], 'skipped': []}
    affected = []
    if (entry.source_entry_id is not None and _allowed(instance.actor, 'edit')
            and entry.is_ready and entry.due_date != due_date):
        entries = list(calendar.entries.select_related('milestone').order_by('entry_key'))
        dates = calendar.date_context()
        effective = {item.entry_key: (item.completed_due_date if item.completed_at is not None else
                     item.open_due_date(source_dates=dates)) for item in entries}
        children = defaultdict(list)
        for item in entries:
            if item.date_kind == DateKind.TASK:
                children[item.source_task_key].append(item)
        pending = deque([(entry.entry_key, due_date)])
        seen = {entry.entry_key}
        while pending:
            source, source_date = pending.popleft()
            for child in children[source]:
                if child.entry_key in seen:
                    raise ValidationError('A task date-source cycle prevents recalculation.')
                seen.add(child.entry_key)
                if child.completed_at is not None or child.due_date_override is not None:
                    result['skipped'].append({'diary_key': instance.key, 'entry_key': child.entry_key, 'name': child.name,
                        'reason': 'Completed' if child.completed_at is not None else 'Manual date override'})
                    continue
                calculated = task_relative_date(source_date, child.day_offset)
                if effective[child.entry_key] != calculated:
                    result['changes'].append({'diary_key': instance.key, 'entry_key': child.entry_key, 'name': child.name,
                        'old_date': effective[child.entry_key], 'new_date': calculated})
                    affected.append((child, calculated))
                pending.append((child.entry_key, calculated))
        # Detect graph, milestone, override or completion changes between review and confirmation.
        snapshot = [(item.entry_key, item.revision, item.date_kind, item.source_task_key, item.day_offset,
                     effective[item.entry_key], item.completed_at, item.due_date_override) for item in entries]
    else:
        snapshot = [(entry.entry_key, entry.revision, entry.due_date)]
    fingerprint = hashlib.sha256(json.dumps([snapshot, result], default=str, sort_keys=True).encode()).hexdigest()
    payload = {'actor': instance.actor.reference, 'diary': str(instance.key), 'entry': str(entry.entry_key),
               'date': str(due_date), 'fingerprint': fingerprint}
    result['confirmation_token'] = signing.dumps(payload, salt=SALT, compress=True)
    return result, affected, payload


def check_confirmation(token, payload):
    try:
        if signing.loads(token, salt=SALT, max_age=1800) == payload:
            return
    except (signing.BadSignature, ValueError, TypeError):
        pass
    raise ValidationError('The date recalculation changed or expired. Review the date change again before confirming.')
