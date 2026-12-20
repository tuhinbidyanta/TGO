project = "TGO"
copyright = "2026 TGO"
release = "0.3.0"
extensions = ["sphinx_design", "sphinx.ext.mathjax"]
html_theme = "pydata_sphinx_theme"
html_title = "TGO · Geoscience"
html_theme_options = {
    "logo": {"text": "TGO  /  0.3.0"},
    "show_toc_level": 2,
    "navbar_end": ["search-button", "theme-switcher"],
    "show_nav_level": 2,
}
html_static_path = ["_static"]
html_css_files = ["tgo.css"]
html_copy_source = False
html_show_sourcelink = False
html_show_sphinx = False
html_context = {"default_mode": "light"}
