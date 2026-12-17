from django.db import migrations, models


def populate_unit_prices(apps, schema_editor):

    OrderItem = apps.get_model("orders", "OrderItem")

    for item in OrderItem.objects.select_related("product"):

        OrderItem.objects.filter(pk=item.pk).update(
            unit_price=item.product.price
        )


class Migration(migrations.Migration):

    dependencies = [
        ("orders", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="orderitem",
            name="unit_price",
            field=models.DecimalField(
                max_digits=10,
                decimal_places=2,
                null=True,
            ),
        ),

        migrations.RunPython(
            populate_unit_prices,
            migrations.RunPython.noop,
        ),

        migrations.AlterField(
            model_name="orderitem",
            name="unit_price",
            field=models.DecimalField(
                max_digits=10,
                decimal_places=2,
            ),
        ),
    ]