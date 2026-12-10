# Маршруты

Корневой URLconf подключает Djoser и Swagger. Ресурсы с простым ключом регистрируются в роутере DRF, а маршруты с составными ключами объявляются явно.

??? note "airport_project/urls.py"

    ```python title="airport_project/urls.py" linenums="1"
    --8<-- "airport_project/urls.py"
    ```

??? note "airport/urls.py"

    ```python title="airport/urls.py" linenums="1"
    --8<-- "airport/urls.py"
    ```
