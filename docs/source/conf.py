import sys
from pathlib import Path

from sphinx_gallery.sorting import FileNameSortKey

# Local helpers (sphinx-gallery reset functions)
sys.path.insert(0, str(Path(__file__).parent / "_ext"))

# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'pyAML Documentation'
copyright = '2026, pyAML Collaboration'
author = 'pyAML Collaboration'
release = ''

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    "sphinx_copybutton",
    "myst_nb",
    "sphinx_design",
    "sphinx_gallery.gen_gallery",
]

templates_path = ['_templates']
exclude_patterns = []

sd_fontawesome_source = "cdn"

myst_enable_extensions = [
    "attrs_inline",
    "deflist",
]
myst_heading_anchors = 3

sphinx_gallery_conf = {
    "reset_modules": ("matplotlib", "gallery_reset.reset_pyaml_registry"),
    "reset_modules_order": "before",
    "examples_dirs": ["../tutorials"],
    "gallery_dirs": ["tutorials"],
    "filename_pattern": r"\.py$",
    "show_memory": False,
    "remove_config_comments": True,
    "min_reported_time": 999999,
    "within_subsection_order": FileNameSortKey("../tutorials"),

    # Binder (cloud notebook)
    "binder": {
        "org": "python-accelerator-middle-layer",
        "repo": "documentation",
        # Binder reads files from this branch. The docs build workflow publishes
        # the generated documentation and notebooks here.
        "branch": "binder",
        "binderhub_url": "https://mybinder.org",
        "dependencies": ["../../binder/requirements.txt"],
        "notebooks_dir": "notebooks",
        "use_jupyter_lab": True,
    },
}

exclude_patterns = [
    "tutorials/**/*.py",
    "tutorials/**/*.ipynb",
    "tutorials/**/*.zip",
    "tutorials/**/*.codeobj.json",
]

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'pydata_sphinx_theme'
html_static_path = ['_static']
html_title = "pyAML Documentation"
html_show_sourcelink = False
html_logo = "_static/_logo/pyaml-logo.svg"
html_css_files = ["custom.css"]
html_sidebars = {
    "reference/index": [],
}
html_theme_options = {
    "secondary_sidebar_items": ["page-toc","sg_download_links", "sg_launcher_links"],
    "pygments_light_style": "default",
    "pygments_dark_style": "monokai",
}
