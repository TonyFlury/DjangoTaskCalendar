"""Preserve initial snapshots while recording explicit manager rescheduling."""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('Diary', '0013_task_relative_due_dates')]
    operations = [migrations.AddField(model_name='calendarentry', name='recalculated_due_date',
                                    field=models.DateField(blank=True, editable=False, null=True))]
