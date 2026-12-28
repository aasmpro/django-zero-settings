"""Capture and validate configuration from Django and explicit keyword overrides."""

from typing import Any, Container, Dict

from django.conf import settings as django_settings
from django.core.exceptions import ImproperlyConfigured

from ._declarations import valid_name


def capture_configuration(
    namespace: str, declared_names: Container[str], overrides: Dict[str, Any], strict: bool
) -> Dict[str, Any]:
    """Merge a shallow snapshot without modifying any source dictionary."""
    configured = getattr(django_settings, namespace, {})
    if not isinstance(configured, dict):
        raise ImproperlyConfigured("%s must be a dictionary." % namespace)
    inputs = dict(configured)
    prefix = namespace + "__"
    for name in dir(django_settings):
        if name.startswith(prefix):
            inputs[name[len(prefix) :]] = getattr(django_settings, name)
    inputs.update(overrides)
    for name in inputs:
        if not valid_name(name):
            raise ImproperlyConfigured("%s invalid setting name %r" % (namespace, name))
        if strict and name not in declared_names:
            raise ImproperlyConfigured("%s__%s is unknown" % (namespace, name))
    return inputs
