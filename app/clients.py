"""
This file contains the client for the metadata extraction application.

Note:
- The DB_CONFIG is overriden from the base class to setup the connection string for the database.
"""

from application_sdk.clients.sql import AsyncBaseSQLClient


class DBClient(AsyncBaseSQLClient):
    DB_CONFIG = {
        "template": "mysql+asyncmy://{user}:{password}@{host}:{port}/{database}",
        "required": ["user", "password", "host", "port", "database"],
    }
