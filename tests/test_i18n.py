"""Comprueba que todos los idiomas tengan las mismas claves y marcadores."""

import re

from core.i18n import (
    DEFAULT_LANGUAGE,
    INNO_NAMES,
    LANGUAGES,
    TRANSLATIONS,
    _normalize_code,
)

PLACEHOLDER = re.compile(r"\{(\w+)\}")


def test_todos_los_idiomas_tienen_diccionario():
    assert set(TRANSLATIONS) == set(LANGUAGES)


def test_mismas_claves_que_el_espanol():
    base = set(TRANSLATIONS[DEFAULT_LANGUAGE])
    for code in LANGUAGES:
        assert set(TRANSLATIONS[code]) == base, code


def test_mismos_marcadores_que_el_espanol():
    base = TRANSLATIONS[DEFAULT_LANGUAGE]
    for code in LANGUAGES:
        for key, text in TRANSLATIONS[code].items():
            assert set(PLACEHOLDER.findall(text)) == set(
                PLACEHOLDER.findall(base[key])
            ), (code, key)


def test_nombres_del_instalador():
    for name, code in INNO_NAMES.items():
        assert _normalize_code(name) == code
        assert code in LANGUAGES
