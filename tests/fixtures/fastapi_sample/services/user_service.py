from database import connect


def list_users(user):
    connect()
    return [user]
