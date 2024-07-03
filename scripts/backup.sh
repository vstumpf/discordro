#!/bin/bash

# Back up the database
# run this from the project's root directory
sqlite3 discordro.db ".backup discordro.db.$(date '+%Y%m%d%H%M%S').backup"
