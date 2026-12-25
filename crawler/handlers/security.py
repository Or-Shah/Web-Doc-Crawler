def is_secure(func):
    def wrapper(url, *args, **kwargs):
        return func(url, *args, **kwargs)
    return wrapper