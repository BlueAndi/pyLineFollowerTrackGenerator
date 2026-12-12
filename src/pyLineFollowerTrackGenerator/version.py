"""This module provides version and author information."""

# MIT License
#
# Copyright (c) 2022 - 2026 Andreas Merkle (web@blue-andi.de)
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

################################################################################
# Imports
################################################################################
import importlib.metadata as meta
import pathlib
import tomllib
from email.utils import parseaddr

################################################################################
# Variables
################################################################################

__version__ = "???"
__author__ = "???"
__email__ = "???"
__repository__ = "???"
__license__ = "???"

################################################################################
# Classes
################################################################################

################################################################################
# Functions
################################################################################

def init_from_metadata():
    """Initialize dunders from importlib.metadata
    Requires that the package was installed.

    Returns:
        list: Tool related informations
    """

    my_metadata = meta.metadata('pyLineFollowerTrackGenerator')
    author_name, author_email = parseaddr(my_metadata['Author-email'])
    repository = next(
        value.removeprefix("repository, ")
        for value in my_metadata.get_all('Project-URL')
        if value.startswith("repository, ")
    )

    return \
        my_metadata['Version'],\
        my_metadata.get('Author') or author_name,\
        author_email,\
        repository,\
        my_metadata['License-Expression']

def init_from_toml():
    """Initialize dunders from pypackage.toml file

    Tried if package wasn't installed.

    Returns:
        list: Tool related informations
    """

    dist_dir = pathlib.Path(__file__).resolve().parents[2]
    toml_file = pathlib.Path.joinpath(dist_dir, "pyproject.toml")
    with toml_file.open("rb") as toml_handle:
        data = tomllib.load(toml_handle)

    return \
        data["project"]["version"],\
        data["project"]["authors"][0]["name"],\
        data["project"]["authors"][0]["email"],\
        data["project"]["urls"]["repository"],\
        data["project"]["license"]

################################################################################
# Main
################################################################################

try:
    __version__, __author__, __email__, __repository__, __license__ = init_from_metadata()

except meta.PackageNotFoundError:
    __version__, __author__, __email__, __repository__, __license__ = init_from_toml()
