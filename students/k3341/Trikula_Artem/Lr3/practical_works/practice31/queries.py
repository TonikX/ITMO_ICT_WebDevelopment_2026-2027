from Lr3.practical_works.practice31.task1_create_objects import create_objects
from Lr3.practical_works.practice31.task2_filter_queries import run_filters
from Lr3.practical_works.practice31.task3_aggregate_queries import run_aggregates


def run():
    owners, owner_rows, car_rows, licenses, ownerships = create_objects()
    run_filters(owners, owner_rows, car_rows, licenses)
    run_aggregates(owner_rows, car_rows, licenses, ownerships)
