"""Module to hold every generalized utility on the SDK."""

import datetime
import functools
import mimetypes
import os
import warnings
from importlib import import_module
from json.decoder import JSONDecodeError

import httpx

from fintoc.constants import DATE_TIME_PATTERN
from fintoc.errors import ApiError, FintocError


def snake_to_pascal(snake_string):
    """Return the snake-cased string as pascal case."""
    return "".join(word.title() for word in snake_string.split("_"))


def singularize(string):
    """Remove the last 's' from a string if exists."""
    return string.rstrip("s")


def is_iso_datetime(string):
    """
    Try to parse a string as an ISO date. If it succeeds, return True.
    Otherwise, return False.
    """
    try:
        datetime.datetime.strptime(string, DATE_TIME_PATTERN)
        return True
    except ValueError:
        pass
    try:
        datetime.datetime.strptime(string, "%Y-%m-%dT%H:%M:%S.%fZ")
        return True
    except ValueError:
        pass
    return False


def get_resource_class(snake_resource_name, value={}):
    """
    Get the class that corresponds to a resource using its
    name (in snake case) and its value.
    """
    if isinstance(value, dict):
        module = import_module("fintoc.resources")
        try:
            return getattr(module, snake_to_pascal(snake_resource_name))
        except AttributeError:
            return getattr(module, "GenericFintocResource")
    if isinstance(value, str) and is_iso_datetime(value):
        return objetize_datetime
    return type(value)


def get_error_class(snake_error_name):
    """
    Given an error name (in snake case), return the appropriate
    error class.
    """
    module = import_module("fintoc.errors")
    return getattr(module, snake_to_pascal(snake_error_name), FintocError)


def can_raise_fintoc_error(function):
    """
    Decorator that catches HTTPStatusError exceptions and raises custom
    Fintoc errors instead.
    """

    def wrapper(*args, **kwargs):
        try:
            return function(*args, **kwargs)
        except httpx.HTTPStatusError as exc:
            raise fintoc_error_from(exc) from None

    return wrapper


def fintoc_error_from(http_error):
    """Build the Fintoc error that corresponds to an HTTPStatusError."""
    try:
        error_data = http_error.response.json()
        if isinstance(error_data, dict):
            error_info = error_data.get("error")
            if isinstance(error_info, dict) and error_info.get("type"):
                error_class = get_error_class(error_info["type"])
                return error_class(error_info)
            if isinstance(error_info, dict) and error_info.get("message"):
                return ApiError(
                    {
                        "type": "api_error",
                        "code": f"http_{http_error.response.status_code}",
                        "message": error_info["message"],
                    }
                )
            flat_message = error_data.get("message") or error_data.get("detail")
            if flat_message:
                return ApiError(
                    {
                        "type": "api_error",
                        "code": f"http_{http_error.response.status_code}",
                        "message": str(flat_message),
                    }
                )
    except (JSONDecodeError, UnicodeDecodeError, AttributeError):
        pass

    fallback_message = (
        http_error.response.text.strip()
        if hasattr(http_error.response, "text") and http_error.response.text
        else f"HTTP {http_error.response.status_code} error"
    )
    return ApiError(
        {
            "type": "api_error",
            "code": f"http_{http_error.response.status_code}",
            "message": fallback_message,
        }
    )


def serialize(object_):
    """Serializes an object."""
    if callable(getattr(object_, "serialize", None)):
        return object_.serialize()
    if isinstance(object_, datetime.datetime):
        return object_.strftime(DATE_TIME_PATTERN)
    return object_


def objetize_datetime(string):
    """Objetizes a datetime string without checking for correctness."""
    try:
        return datetime.datetime.strptime(string, DATE_TIME_PATTERN)
    except ValueError:
        return datetime.datetime.strptime(string, "%Y-%m-%dT%H:%M:%S.%fZ")


def objetize(klass, client, data, handlers={}, methods=[], path=None):
    """Transform the :data: object into an object with class :klass:."""
    if data is None:
        return None
    if klass in [str, int, float, dict, bool, objetize_datetime]:
        return klass(data)
    return klass(client, handlers, methods, path, **data)


def objetize_generator(generator, klass, client, handlers={}, methods=[], path=None):
    """
    Transform a generator of dictionaries into a generator of
    objects with class :klass:. Pages are fetched while iterating, outside
    the scope of :can_raise_fintoc_error:, so HTTP errors are converted here.
    """
    try:
        for element in generator:
            yield objetize(klass, client, element, handlers, methods, path)
    except httpx.HTTPStatusError as exc:
        raise fintoc_error_from(exc) from None


def deprecate(message=None):
    """
    Decorator to mark functions or methods as deprecated.
    """

    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            warning_message = message or (
                f"{func.__name__} is deprecated and will be removed in a"
                " future version."
            )
            warnings.warn(warning_message, category=DeprecationWarning, stacklevel=2)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def build_file_payload(file, default_filename="file"):
    """
    Build the httpx file tuple from a path or a binary file-like object.
    Nameless file-like objects use :default_filename:, because servers only
    treat multipart parts with a filename as uploaded files.
    """
    if isinstance(file, (str, os.PathLike)):
        filename = os.path.basename(os.fspath(file))
        content_type = mimetypes.guess_type(filename)[0]
        return (filename, open(file, "rb"), content_type)  # noqa: SIM115

    name = getattr(file, "name", None)
    filename = os.path.basename(name) if isinstance(name, str) else ""
    filename = filename or default_filename
    content_type = mimetypes.guess_type(filename)[0]
    return (filename, file, content_type)
