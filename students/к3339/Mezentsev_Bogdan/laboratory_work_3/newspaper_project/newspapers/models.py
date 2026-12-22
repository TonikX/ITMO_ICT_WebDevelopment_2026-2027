from django.db import models


class Newspaper(models.Model):
    title = models.CharField(max_length=200)
    publication_index = models.CharField(max_length=20, unique=True)
    editor_last_name = models.CharField(max_length=100)
    editor_first_name = models.CharField(max_length=100)
    editor_middle_name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=10, decimal_places=2)


class Release(models.Model):
    newspaper = models.ForeignKey(
        Newspaper, on_delete=models.CASCADE, related_name="releases"
    )
    number = models.PositiveIntegerField()
    publication_date = models.DateField()


class PrintShop(models.Model):
    name = models.CharField(max_length=200)
    address = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)


class PostOffice(models.Model):
    number = models.CharField(max_length=20, unique=True)
    address = models.CharField(max_length=255)

class Printing(models.Model):
    release = models.ForeignKey(
        Release, on_delete=models.CASCADE, related_name="printings"
    )
    print_shop = models.ForeignKey(
        PrintShop, on_delete=models.CASCADE, related_name="printings"
    )
    copies = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["release", "print_shop"],
                name="unique_release_print_shop",
            ),
            models.CheckConstraint(
                condition=models.Q(copies__gt=0),
                name="printing_copies_gt_zero",
            ),
        ]


class Delivery(models.Model):
    printing = models.ForeignKey(
        Printing, on_delete=models.CASCADE, related_name="deliveries"
    )
    post_office = models.ForeignKey(
        PostOffice, on_delete=models.CASCADE, related_name="deliveries"
    )
    copies = models.PositiveIntegerField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["printing", "post_office"],
                name="unique_printing_post_office",
            ),
            models.CheckConstraint(
                condition=models.Q(copies__gt=0),
                name="delivery_copies_gt_zero",
            ),
        ]
