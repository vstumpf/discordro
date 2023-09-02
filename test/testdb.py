import asyncio
import sqlite3
import logging
import aiosqlite


import config
import db as dbclient

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


async def main():
    SERVER_ID = 413134219473059860
    ALF_ID = 971553097170173992

    await dbclient.drop_table(really=False)

    await dbclient.create_tables()

    token = await dbclient.generate_token(
        SERVER_ID, 5, token="A_EFtex5gPfD4H9D6AtQlaUHu0k"
    )
    await dbclient.generate_token(ALF_ID, 10, token="dev_12345ALFHEIMRO")
    await dbclient.check_token(SERVER_ID, 50, token)

    async with aiosqlite.connect(
        config.sqlite, detect_types=sqlite3.PARSE_DECLTYPES
    ) as db:
        for row in await db.execute_fetchall("SELECT * FROM tokens"):
            logger.info(row)


asyncio.run(main())
