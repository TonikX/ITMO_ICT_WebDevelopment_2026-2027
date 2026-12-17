import os
import sys
from pathlib import Path

from django.core.management import execute_from_command_line

if __name__ == "__main__":
    # Модели и представления берём из учебного example_2310.
    example = Path(__file__).resolve().parent / "upstream" / "example_2310"
    sys.path.insert(0, str(example))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "practice_settings")
    execute_from_command_line(sys.argv)
