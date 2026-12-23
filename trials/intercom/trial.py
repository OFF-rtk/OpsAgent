"""Tries Intercom for real. Outline only: the tests come first."""
PATH = "/webhooks/intercom"


def run(settings, *, api, folder, tunnel, ask, open_page, wait, settle):
    raise NotImplementedError


def load_settings(start):
    raise NotImplementedError


def signature_is_good(raw, signature, secret):
    raise NotImplementedError


def leftovers(value):
    raise NotImplementedError


class Output:
    def __init__(self, settings, folder):
        raise NotImplementedError


class Listener:
    def __init__(self, secret):
        raise NotImplementedError


class Replacer:
    def __call__(self, value):
        raise NotImplementedError
