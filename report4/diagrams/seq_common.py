"""Participant styles shared by the sequence-diagram scripts (one colour per layer)."""
from sawpdraw.sequence import Sequence


def new():
    return Sequence()


def page(sd, pid, name, stereo='React page'):
    sd.part(pid, name, stereo, color='blue')


def ctl(sd, pid, name, stereo='API controller'):
    sd.part(pid, name, stereo, color='orange')


def svc(sd, pid, name, stereo='service'):
    sd.part(pid, name, stereo, color='green')


def repo(sd, pid, name='Repository', stereo='IUnitOfWork · EF Core'):
    sd.part(pid, name, stereo, color='yellow')


def infra(sd, pid, name, stereo='infrastructure'):
    sd.part(pid, name, stereo, color='purple')


def db(sd, pid='db', name='SQL Server', stereo='SAWP_DB'):
    sd.db(pid, name, stereo)
