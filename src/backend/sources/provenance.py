from urllib.parse import urlsplit

HOSTS = {
    "www.centralparknyc.org",
    "www.metmuseum.org",
    "www.moma.org",
    "grandcentralterminal.com",
    "www.chelseamarket.com",
    "visitorcenter.nypl.org",
    "nycgovparks.org",
    "www.nps.gov",
    "www.nyc.gov",
    "registrar.cornell.edu",
    "www.ourbus.com",
    "www.fcs.cornell.edu",
    "www.flyithaca.com",
    "tcatbus.com",
    "naturalhistory.si.edu",
    "americanhistory.si.edu",
    "hirshhorn.si.edu",
    "africa.si.edu",
    "asia.si.edu",
}


def trusted(url):
    u = urlsplit(str(url))
    return u.scheme == "https" and u.netloc in HOSTS
