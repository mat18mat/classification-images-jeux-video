"""Compile le module Cython ml_core (bibliothèque C++ ↔ Python)."""

from __future__ import annotations

import sys
from pathlib import Path

from Cython.Build import cythonize
from setuptools import Extension, setup

RACINE = Path(__file__).resolve().parents[1]
BUILD = RACINE / "cpp_lib" / "build"
INCLUDE = RACINE / "cpp_lib" / "include"
SRC = RACINE / "cpp_lib" / "src"

extra_compile = []
extra_link = []
if sys.platform == "win32":
    extra_compile.append("-DML_CORE_BUILD_SHARED")
    libraries = ["ml", "ml_core"]
else:
    extra_compile.append("-DML_CORE_BUILD_SHARED")
    libraries = ["ml", "ml_core"]

extensions = [
    Extension(
        "ml_core",
        sources=[str(Path(__file__).parent / "ml_core.pyx")],
        include_dirs=[str(INCLUDE)],
        library_dirs=[str(BUILD)],
        libraries=libraries,
        language="c++",
        extra_compile_args=extra_compile,
    ),
]

setup(
    name="ml_core",
    ext_modules=cythonize(
        extensions,
        compiler_directives={"language_level": "3"},
    ),
    zip_safe=False,
)
