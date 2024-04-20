from typing import List, Tuple, Union
import logging

import secrets
import datetime
import sqlite3
import aiosqlite

import config

from models.ServerInfo import ServerInfo


logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


def connect():
    """
    Connect to the database
    """
    return aiosqlite.connect(config.sqlite, detect_types=sqlite3.PARSE_DECLTYPES)


async def check_token(server_id: int, members: int, token: str) -> tuple[int, bool]:
    """
    Validate token and server_id
    0 on success.
    1 on token not found.
    2 on server_id failure.
    3 on max_members not enough
    """
    async with connect() as db:
        async with db.execute(
            "SELECT server_id, max_members, premium FROM tokens WHERE token = ?",
            (token,),
        ) as cursor:
            for _server_id, _max_members, _is_premium in await cursor.fetchall():
                if server_id != int(_server_id):
                    logger.error("server_id doesn't match")
                    return 2, False

                # if members > _max_members:
                #     logger.warning(
                #         "Max members %d is less than %d", _max_members, members
                #     )
                #     return 3, False

                logger.debug("Token and server_id found!")
                return 0, _is_premium == 1

    logger.error("Token not found!")
    return 1, False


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
            expiration timestamp,
            premium INTEGER
        )
        """
        )

        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS request_channels (
            server_id TEXT,
            account_id INTEGER,
            channel_id TEXT
        )
        """
        )

        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS server_configs (
            server_id TEXT,
            name TEXT,
            value TEXT,
            PRIMARY KEY(server_id, name)
        )
        """
        )

        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS channel_configs (
            server_id TEXT,
            channel_id TEXT,
            name TEXT,
            value TEXT,
            PRIMARY KEY(server_id, channel_id, name)
        )
        """
        )

        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS server_info (
            server_id TEXT,
            server_name TEXT,
            owner_id TEXT,
            owner_name TEXT,
            PRIMARY KEY(server_id)
        )
        """
        )

        
        await db.execute(
            """
        CREATE TABLE IF NOT EXISTS server_features (
            server_id TEXT,
            feature_id INTEGER,
            PRIMARY KEY(server_id, feature_id)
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


async def get_request_channel_for_accountid(
    server_id: int, account_id: int
) -> Union[int, None]:
    """
    Return the channel id for server/account id if exists, otherwise None
    """
    async with connect() as db:
        async with db.execute(
            """
SELECT channel_id FROM request_channels
WHERE
    server_id = ?
AND account_id = ?""",
            (str(server_id), account_id),
        ) as cursor:
            for (_channel_id,) in await cursor.fetchall():
                return int(_channel_id)
    return None


async def set_request_channel_for_accountid(
    server_id: int, account_id: int, chan_id: int
) -> None:
    """
    Return the channel id for server/account id if exists, otherwise None
    """
    async with connect() as db:
        await db.execute(
            """
INSERT INTO request_channels(server_id, account_id, channel_id)
VALUES (?, ?, ?)""",
            (str(server_id), account_id, str(chan_id)),
        )
        await db.commit()
    return None


async def get_all_channels_for_server(server_id: int) -> List[Tuple[int, int]]:
    """
    Return all channels for this server_id
    """
    l: List[Tuple[int, int]] = []

    async with connect() as db:
        async with db.execute(
            """
SELECT channel_id, account_id
FROM request_channels
WHERE
    server_id = ?""",
            (str(server_id),),
        ) as cursor:
            for channel_id, account_id in await cursor.fetchall():
                l.append((int(channel_id), account_id))

    return l


async def del_channel(server_id: int, channel_id: int):
    """
    Delete channel from table
    """
    async with connect() as db:
        await db.execute(
            """
DELETE FROM request_channels
WHERE server_id = ? AND channel_id = ?""",
            (str(server_id), str(channel_id)),
        )
        await db.commit()


async def get_server_config(server_id: int) -> dict[str, str]:
    """
    Get all configs for this server
    """
    d: dict[str, str] = {}

    async with connect() as db:
        async with db.execute(
            """
SELECT name, value
FROM server_configs
WHERE server_id = ?""",
            (str(server_id),),
        ) as cursor:
            for name, value in await cursor.fetchall():
                d[name] = value
    return d


async def set_server_config(server_id: int, name: str, value: str):
    """
    Save a config for this server
    """
    async with connect() as db:
        await db.execute(
            """
REPLACE INTO server_configs(server_id, name, value)
VALUES (?, ?, ?)""",
            (str(server_id), name, value),
        )
        await db.commit()


async def unset_server_config(server_id: int, name: str):
    """
    Save a config for this server
    """
    async with connect() as db:
        await db.execute(
            """
DELETE FROM server_configs
WHERE (server_id = ? AND name = ?)""",
            (str(server_id), name),
        )
        await db.commit()


async def get_channel_configs(server_id: int) -> dict[str, dict[str, str]]:
    """
    Get all configs for this server
    """
    d: dict[str, dict[str, str]] = {}

    async with connect() as db:
        async with db.execute(
            """
SELECT channel_id, name, value
FROM channel_configs
WHERE server_id = ?""",
            (str(server_id),),
        ) as cursor:
            for channel_id, name, value in await cursor.fetchall():
                if channel_id not in d:
                    d[channel_id] = {}
                d[channel_id][name] = value
    return d


async def set_channel_config(server_id: int, channel_id: int, name: str, value: str):
    """
    Save a config for this server
    """
    async with connect() as db:
        await db.execute(
            """
REPLACE INTO channel_configs(server_id, channel_id, name, value)
VALUES (?, ?, ?, ?)""",
            (str(server_id), str(channel_id), name, value),
        )
        await db.commit()


async def update_server_info(server_info: ServerInfo):
    async with connect() as db:
        await db.execute(
            """
INSERT INTO server_info(server_id, server_name, owner_id, owner_name)
VALUES (?, ?, ?, ?)
ON CONFLICT(server_id) DO UPDATE SET
    owner_id=excluded.owner_id,
    owner_name=excluded.owner_name
WHERE
    server_info.owner_name <> excluded.owner_name
    AND excluded.owner_name IS NOT NULL
    AND excluded.owner_name <> \"\"
    """,
            (
                server_info.server_id,
                server_info.server_name,
                server_info.owner_id,
                server_info.owner_name,
            ),
        )
        await db.commit()


async def get_server_features(server_id: int) -> List[int]:
    """
    Return all features for this server
    """
    l: List[int] = []
    async with connect() as db:
        async with db.execute(
            """
SELECT feature_id
FROM server_features
WHERE
    server_id = ?""",
            (str(server_id),),
        ) as cursor:
            for (feature,) in await cursor.fetchall():
                l.append(feature)
    return l


async def set_server_feature(server_id: int, feature: int):
    async with connect() as db:
        await db.execute(
            """
REPLACE INTO server_features(server_id, feature_id)
VALUES (?, ?)""",
            (str(server_id), feature)
        )
        await db.commit()

async def unset_server_feature(server_id: int, feature: int):
    async with connect() as db:
        await db.execute(
            """
DELETE FROM server_features
WHERE (server_id = ? AND feature_id = ?)""",
            (str(server_id), feature)
        )
        await db.commit()
