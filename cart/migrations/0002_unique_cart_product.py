from django.db import migrations, models
from django.db.models import Count, Sum


def merge_duplicate_items(apps, schema_editor):

    CartItem = apps.get_model("cart", "CartItem")
    items = CartItem.objects.using(
        schema_editor.connection.alias
    )

    duplicates = list(
        items.values("cart_id", "product_id")
        .annotate(
            count=Count("id"),
            total=Sum("quantity"),
        )
        .filter(count__gt=1)
    )

    for group in duplicates:

        matching = items.filter(
            cart_id=group["cart_id"],
            product_id=group["product_id"],
        )

        first = matching.order_by("id").first()

        items.filter(pk=first.pk).update(
            quantity=group["total"]
        )

        matching.exclude(pk=first.pk).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("cart", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(
            merge_duplicate_items,
            migrations.RunPython.noop,
        ),

        migrations.AddConstraint(
            model_name="cartitem",
            constraint=models.UniqueConstraint(
                fields=["cart", "product"],
                name="unique_cart_product",
            ),
        ),
    ]