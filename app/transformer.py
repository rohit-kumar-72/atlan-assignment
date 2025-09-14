import json
from typing import Dict, List
from dataclasses import dataclass

from application_sdk.transformers.atlas import AtlasTransformer


# Your own lightweight Asset models
@dataclass
class Asset:
    name: str
    qualified_name: str = ""


@dataclass
class Table(Asset):
    database_name: str = ""
    schema_name: str = ""
    connection_qualified_name: str = ""

    @classmethod
    def create(cls, name, database_name, schema_name, connection_qualified_name):
        qualified_name = f"{connection_qualified_name}/{database_name}/{schema_name}/{name}"
        return cls(
            name=name,
            database_name=database_name,
            schema_name=schema_name,
            connection_qualified_name=connection_qualified_name,
            qualified_name=qualified_name,
        )


@dataclass
class Column(Asset):
    data_type: str = ""
    order: int = 0
    table_qualified_name: str = ""

    @classmethod
    def create(cls, name, data_type, order, table_qualified_name):
        qualified_name = f"{table_qualified_name}/{name}"
        return cls(
            name=name,
            data_type=data_type,
            order=order,
            table_qualified_name=table_qualified_name,
            qualified_name=qualified_name,
        )


class DBAtlasTransformer(AtlasTransformer):
    """
    Transforms the JSON output from the extraction activity into Atlan assets.
    """

    def transform(self, raw_data: str, workflow_args: Dict) -> List[Asset]:
        connection_qn = self.get_connection_qualified_name(workflow_args)
        raw_metadata = json.loads(raw_data)
        assets: List[Asset] = []

        for table_data in raw_metadata:
            schema_name = table_data["schema_name"]
            table_name = table_data["table_name"]

            table_asset = Table.create(
                name=table_name,
                database_name=self.get_database_name(workflow_args),
                schema_name=schema_name,
                connection_qualified_name=connection_qn,
            )
            assets.append(table_asset)

            for i, column_data in enumerate(table_data["columns"], start=1):
                column_asset = Column.create(
                    name=column_data["name"],
                    data_type=column_data["type"],
                    order=i,
                    table_qualified_name=table_asset.qualified_name,
                )
                assets.append(column_asset)

        return assets
