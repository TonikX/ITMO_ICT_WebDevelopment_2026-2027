from pathlib import Path


def on_page_markdown(markdown, page, config, **kwargs):
    folder = Path(config["docs_dir"]) / Path(page.file.src_path).parent / "images"
    for key, title in [
        ("schedule", "Расписание учебной группы"),
        ("grades", "Выставление семестровых оценок"),
        ("statement", "Сводная ведомость"),
        ("warriors", "Каталог воинов"),
        ("cors", "Заголовки ответа на предварительный запрос"),
    ]:
        image = f"![{title}](images/{key}.png)" if (folder / f"{key}.png").is_file() else ""
        markdown = markdown.replace(f"<!-- {key} -->", image)
    return markdown
