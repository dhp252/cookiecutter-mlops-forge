#!/usr/bin/env python
import re
import sys

MODULE_REGEX = r"^[_a-zA-Z][_a-zA-Z0-9]+$"
project_slug = "{{ cookiecutter.project_slug }}"

if not re.match(MODULE_REGEX, project_slug):
    print(
        f"ERROR: The project slug ({project_slug}) is not a valid Python module name. "
        "Please use _ instead of - and don't use special characters."
    )
    sys.exit(1)
