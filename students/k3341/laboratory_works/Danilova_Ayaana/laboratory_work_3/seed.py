from datetime import date
from decimal import Decimal
from uuid import NAMESPACE_URL, uuid5

from django.db import transaction

from shop.models import (
    Author,
    Book,
    Contract,
    ContractStatus,
    Customer,
    Employee,
    EmployeeRole,
    FinancialTransaction,
    Order,
    OrderStatus,
    TransactionType,
)
from shop.serializers import BookSerializer, ContractSerializer, OrderSerializer

DEMO_YEAR = 2026


@transaction.atomic
def seed():
    authors = [
        Author.objects.get_or_create(
            email=f"demo.author{index}@example.com",
            defaults={"first_name": first, "last_name": last},
        )[0]
        for index, (first, last) in enumerate(
            [("Анна", "Орлова"), ("Илья", "Волков"), ("Мария", "Соколова")], start=1,
        )
    ]
    employees = [
        Employee.objects.get_or_create(
            email=f"demo.employee{index}@example.com",
            defaults={"first_name": first, "last_name": last, "role": role},
        )[0]
        for index, (first, last, role) in enumerate(
            [
                ("Елена", "Петрова", EmployeeRole.MANAGER),
                ("Павел", "Ким", EmployeeRole.MANAGER),
                ("Ольга", "Морозова", EmployeeRole.EDITOR),
                ("Денис", "Лебедев", EmployeeRole.EDITOR),
            ],
            start=1,
        )
    ]
    manager, second_manager, editor, second_editor = employees
    catalog = [
        ("Основы книжного дизайна", manager, 1, 180, True, "850.00"),
        ("Практика редактуры", manager, 2, 240, False, "990.00"),
        ("История иллюстрации", second_manager, 3, 320, True, "1500.00"),
        ("Шрифты и вёрстка", second_manager, 5, 210, True, "1100.00"),
        ("Рукопись в работе", manager, None, 120, False, "650.00"),
    ]
    books = []
    for index, (title, owner, month, pages, illustrated, price) in enumerate(catalog, start=1):
        royalty = Decimal(12000 + index * 3000)
        contract, _ = Contract.objects.get_or_create(
            number=f"DEMO-C-{index:02}",
            defaults={"manager": owner, "royalty": royalty},
        )
        book = Book.objects.filter(isbn=f"97800000000{index:02}").first()
        if book is None:
            shares = ["60.00", "40.00"] if index == 1 else ["100.00"]
            contributors = [authors[0], authors[1]] if index == 1 else [authors[index % len(authors)]]
            serializer = BookSerializer(data={
                "contract": contract.pk,
                "isbn": f"97800000000{index:02}",
                "title": title,
                "pages": pages,
                "illustrated": illustrated,
                "price": price,
                "published_on": date(DEMO_YEAR, month, 22) if month else None,
                "authors": [
                    {
                        "author": author.pk, "position": position,
                        "royalty_share": share, "contract_signed": month is not None,
                    }
                    for position, (author, share) in enumerate(zip(contributors, shares, strict=True), start=1)
                ],
                "editors": [
                    {"editor": person.pk, "is_responsible": position == 0}
                    for position, person in enumerate(
                        [editor, second_editor] if illustrated else [second_editor],
                    )
                ],
            })
            serializer.is_valid(raise_exception=True)
            book = serializer.save()
        books.append(book)

        if month and contract.status == ContractStatus.DRAFT:
            serializer = ContractSerializer(contract, data={
                "status": ContractStatus.SIGNED,
                "signed_on": date(DEMO_YEAR, month, 10),
            }, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

        if month and contract.status == ContractStatus.SIGNED:
            FinancialTransaction.objects.get_or_create(
                pk=uuid5(NAMESPACE_URL, f"print-shop/demo/royalty/{index}"),
                defaults={
                    "contract": contract,
                    "transacted_on": date(DEMO_YEAR, month, 15),
                    "type": TransactionType.EXPENSE,
                    "amount": royalty,
                    "description": "Демонстрационная выплата гонорара",
                },
            )

    customers = [
        Customer.objects.get_or_create(
            email=f"demo.customer{index}@example.com",
            defaults={"name": name, "phone": f"+1-202-555-010{index}"},
        )[0]
        for index, name in enumerate(["Книжный магазин «Полка»", "Библиотека «Диалог»"], start=1)
    ]
    sample_orders = [
        (customers[0], 3, OrderStatus.COMPLETED, [(books[0], 12), (books[1], 6)]),
        (customers[1], 5, OrderStatus.PAID, [(books[2], 8), (books[3], 4)]),
        (customers[0], 6, OrderStatus.NEW, [(books[3], 3)]),
    ]
    for index, (customer, month, status, lines) in enumerate(sample_orders, start=1):
        number = f"DEMO-O-{index:02}"
        order = Order.objects.filter(number=number).first()
        if order is None:
            serializer = OrderSerializer(data={
                "customer": customer.pk,
                "number": number,
                "ordered_on": date(DEMO_YEAR, month, 25),
                "status": status,
                "items": [
                    {"book": book.pk, "quantity": quantity, "purchase_price": book.price}
                    for book, quantity in lines
                ],
            })
            serializer.is_valid(raise_exception=True)
            order = serializer.save()

        if order.status in (OrderStatus.PAID, OrderStatus.COMPLETED):
            FinancialTransaction.objects.get_or_create(
                pk=uuid5(NAMESPACE_URL, f"print-shop/demo/payment/{index}"),
                defaults={
                    "order": order,
                    "transacted_on": order.ordered_on,
                    "type": TransactionType.INCOME,
                    "amount": sum(item.quantity * item.purchase_price for item in order.items.all()),
                    "description": "Демонстрационная оплата заказа",
                },
            )


if __name__ == "__main__":
    seed()
    print(f"Демонстрационные данные за {DEMO_YEAR} год готовы.")

    # 5-aAClMrug