from typing import Union
import logging

import secrets
import datetime
import sqlite3
import aiosqlite

import config


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def connect():
    """
    Connect to the database
    """
    return aiosqlite.connect(config.sqlite, detect_types=sqlite3.PARSE_DECLTYPES)


async def check_token(server_id: int, members: int, token: str) -> int:
    """
    Validate token and server_id
    0 on success.
    1 on token not found.
    2 on server_id failure.
    3 on max_members not enough
    """
    async with connect() as db:
        async with db.execute(
            "SELECT server_id, max_members FROM tokens WHERE token = ?", (token,)
        ) as cursor:
            for _server_id, _max_members in await cursor.fetchall():
                if server_id != int(_server_id):
                    logger.error("server_id doesn't match")
                    return 2

                if members > _max_members:
                    logger.warning(
                        "Max members %d is less than %d", _max_members, members
                    )
                    return 3

                logger.debug("Token and server_id found!")
                return 0

    logger.error("Token not found!")
    return 1


async def generate_token(
    server_id: int, max_members: int, /, token: Union[str, None] = None
) -> str:
    """
    Validate token and server_id
    True on success, False on failure
    """
    if not token:
        token = secrets.token_urlsafe(20)
    expiration = datetime.datetime.now() + datetime.timedelta(days=1)
    async with connect() as db:
        await db.execute(
            """
        INSERT INTO tokens(
            server_id, token, max_members, expiration)
        VALUES (?, ?, ?, ?)
        """,
            (str(server_id), token, max_members, expiration),
        )
        await db.commit()
    return token


async def get_token_for_server(server_id: int) -> Union[str, None]:
    """
    Return the token if exists, otherwise None
    """
    async with connect() as db:
        async with db.execute(
            "SELECT token FROM tokens WHERE server_id = ?", (str(server_id),)
        ) as cursor:
            for (_token,) in await cursor.fetchall():
                return _token
    return None


async def create_tables() -> bool:
    """
    Create table
    """
    async with connect() as db:
        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS tokens (
            server_id TEXT,
            token TEXT UNIQUE,
            max_members INTEGER,
            expiration timestamp
        )
        """
        )

        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS request_channels (
            server_id TEXT,
            account_id INTEGER,
            channel_id TEXT,
        )
        """
        )

        await db.commit()
    return True


async def drop_table(really: bool = False) -> bool:
    """Drop table"""
    if not really:
        return False
    async with connect() as db:
        await db.execute(
            """
        DROP TABLE tokens
        """
        )
        await db.commit()
    return True
