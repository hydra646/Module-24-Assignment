from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("hospital", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="doctor",
            name="experience",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="patient",
            name="age",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="patient",
            name="blood_group",
            field=models.CharField(blank=True, max_length=10),
        ),
        migrations.AddField(
            model_name="medicine",
            name="unit",
            field=models.CharField(blank=True, max_length=50),
        ),
        migrations.AlterField(
            model_name="appointment",
            name="appointment_date",
            field=models.DateTimeField(),
        ),
        migrations.AlterField(
            model_name="appointment",
            name="status",
            field=models.CharField(choices=[("pending", "Pending"), ("approved", "Approved"), ("completed", "Completed"), ("cancelled", "Cancelled")], default="pending", max_length=20),
        ),
        migrations.AlterUniqueTogether(
            name="appointment",
            unique_together={("doctor", "appointment_date")},
        ),
        migrations.RemoveField(
            model_name="appointment",
            name="appointment_time",
        ),
        migrations.RemoveField(
            model_name="appointment",
            name="reason",
        ),
        migrations.RemoveField(
            model_name="appointment",
            name="notes",
        ),
        migrations.AlterModelOptions(
            name="appointment",
            options={"ordering": ["-appointment_date"]},
        ),
        migrations.RenameField(
            model_name="prescription",
            old_name="advice",
            new_name="notes",
        ),
        migrations.RenameField(
            model_name="prescriptionmedicine",
            old_name="duration_days",
            new_name="duration",
        ),
        migrations.RemoveField(
            model_name="prescriptionmedicine",
            name="frequency",
        ),
        migrations.RemoveField(
            model_name="prescriptionmedicine",
            name="notes",
        ),
        migrations.RenameField(
            model_name="bill",
            old_name="total_amount",
            new_name="amount",
        ),
        migrations.AddField(
            model_name="bill",
            name="paid",
            field=models.BooleanField(default=False),
        ),
        migrations.RemoveField(
            model_name="bill",
            name="status",
        ),
        migrations.RemoveField(
            model_name="bill",
            name="paid_at",
        ),
        migrations.RemoveField(
            model_name="bill",
            name="payment_method",
        ),
    ]
