from .models.url import Url
from api.dtos import UserJob


def is_allowed_user_url(url: Url, userjob: UserJob):

    if userjob.url.greater_ornot_equal(url):
        return False

    if userjob.allowed_hosts:
        for host in userjob.allowed_hosts:
            if host != url.host:
                return False

    if userjob.unallowed_urls:
        for un_url in userjob.unallowed_urls:
            if url.equal(un_url):
                return False
    
    return True
