from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("theapp", "0021_brandregistration_your_name_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="LLMUsage",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("day", models.DateField(unique=True)),
                ("request_count", models.PositiveIntegerField(default=0)),
            ],
        ),
    ]
