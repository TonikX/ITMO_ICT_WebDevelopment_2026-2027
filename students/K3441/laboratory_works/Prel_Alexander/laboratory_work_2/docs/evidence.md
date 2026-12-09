# Протокол проверки ЛР2

Прель Александр · К3441

Выполнено 2026-12-09T16:09:36+03:00.

Тесты используют отдельную базу `test_prel_lr2`. Проверяются практики, бронирования, роли и страницы гостиниц.

## `tools/lr2.py manage check`

Код завершения: **0**

```text
System check identified no issues (0 silenced).
```

## `tools/lr2.py manage makemigrations --check --dry-run`

Код завершения: **0**

```text
No changes detected
```

## `tools/lr2.py test`

Код завершения: **0**

```text
Creating test database for alias 'default' ('test_prel_lr2')...
Operations to perform:
  Synchronize unmigrated apps: messages, staticfiles
  Apply all migrations: admin, auth, contenttypes, hotels, project_first_app, sessions
Synchronizing apps without migrations:
  Creating tables...
    Running deferred SQL...
Running migrations:
  Applying contenttypes.0001_initial... OK
  Applying contenttypes.0002_remove_content_type_name... OK
  Applying auth.0001_initial... OK
  Applying auth.0002_alter_permission_name_max_length... OK
  Applying auth.0003_alter_user_email_max_length... OK
  Applying auth.0004_alter_user_username_opts... OK
  Applying auth.0005_alter_user_last_login_null... OK
  Applying auth.0006_require_contenttypes_0002... OK
  Applying auth.0007_alter_validators_add_error_messages... OK
  Applying auth.0008_alter_user_username_max_length... OK
  Applying auth.0009_alter_user_last_name_max_length... OK
  Applying auth.0010_alter_group_name_max_length... OK
  Applying auth.0011_update_proxy_permissions... OK
  Applying auth.0012_alter_user_first_name_max_length... OK
  Applying project_first_app.0001_initial... OK
  Applying admin.0001_initial... OK
  Applying admin.0002_logentry_remove_auto_add... OK
  Applying admin.0003_logentry_add_action_flag_choices... OK
  Applying hotels.0001_initial... OK
  Applying sessions.0001_initial... OK
System check identified no issues (0 silenced).
test_booking_create_edit_delete_with_price_snapshot (hotels.tests.HotelTests) ... ok
test_catalog_filters_availability_and_malformed_values (hotels.tests.HotelTests) ... ok
test_catalog_pagination_keeps_filters (hotels.tests.HotelTests) ... ok
test_client_staff_check_in_out_and_state_transitions (hotels.tests.HotelTests) ... ok
test_cyrillic_search_is_case_insensitive (hotels.tests.HotelTests) ... ok
test_django_admin_can_check_in_and_check_out (hotels.tests.HotelTests) ... ok
test_future_booking_cannot_be_checked_in (hotels.tests.HotelTests) ... ok
test_guest_can_browse_but_writes_require_login (hotels.tests.HotelTests) ... ok
test_invalid_booking_dates_capacity_and_overlap (hotels.tests.HotelTests) ... ok
test_month_report_uses_actual_stay_overlap_and_hotel_filter (hotels.tests.HotelTests) ... ok
test_other_user_cannot_view_modify_or_delete_reservation (hotels.tests.HotelTests) ... ok
test_post_forms_enforce_csrf (hotels.tests.HotelTests) ... ok
test_review_rating_dates_author_and_html_escaping (hotels.tests.HotelTests) ... ok
test_staff_routes_reject_regular_users (hotels.tests.HotelTests) ... ok
test_admin_custom_user_fields_and_all_models (project_first_app.tests.PracticeTests) ... ok
test_car_cbv_create_update_delete (project_first_app.tests.PracticeTests) ... ok
test_csrf_and_post_only_logout (project_first_app.tests.PracticeTests) ... ok
test_owner_form_rejects_future_birth_date (project_first_app.tests.PracticeTests) ... ok
test_owner_form_saves_custom_user_fields_and_hashed_password (project_first_app.tests.PracticeTests) ... ok
test_ownership_intersection_rejected_and_adjacent_allowed (project_first_app.tests.PracticeTests) ... ok
test_ownership_invalid_dates (project_first_app.tests.PracticeTests) ... ok
test_practice_is_staff_only_including_write_endpoints (project_first_app.tests.PracticeTests) ... ok
test_registration_cannot_elevate_privileges (project_first_app.tests.PracticeTests) ... ok
test_search_filter_and_pagination (project_first_app.tests.PracticeTests) ... ok
test_simultaneous_bookings_only_one_wins (hotels.tests.BookingConcurrencyTests) ... ok

----------------------------------------------------------------------
Ran 25 tests in 1.146s

OK
Destroying test database for alias 'default' ('test_prel_lr2')...
```

Сценарий и снимки из браузера приведены в [отчёте](report.md#browser).
