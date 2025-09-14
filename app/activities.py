# app/activities.py
"""
PostgreSQL Metadata Extraction Activities.

This file contains the activities for extracting metadata from a PostgreSQL database.
Follows the same style as ExcelMetadataExtractionActivities for consistency.
"""

import json
import os
from typing import Any, Dict, Optional, List

import psycopg
from application_sdk.activities.common.models import ActivityStatistics
from application_sdk.activities.common.utils import auto_heartbeater
from application_sdk.activities.metadata_extraction.sql import (
    BaseSQLMetadataExtractionActivities,
)
from application_sdk.observability.decorators.observability_decorator import (
    observability,
)
from application_sdk.observability.logger_adaptor import get_logger
from application_sdk.observability.metrics_adaptor import get_metrics
from application_sdk.observability.traces_adaptor import get_traces
from temporalio import activity

logger = get_logger(__name__)
activity.logger = logger
metrics = get_metrics()
traces = get_traces()


class DBMetadataExtractionActivities(BaseSQLMetadataExtractionActivities):

    @observability(logger=logger, metrics=metrics, traces=traces)
    @activity.defn
    @auto_heartbeater
    async def fetch_databases(
        self, workflow_args: Dict[str, Any]
    ) -> Optional[ActivityStatistics]:
        """Connect to PostgreSQL and store client and connection details."""
        try:
            connection_details = workflow_args.get("connection_details")
            if not connection_details:
                logger.error("No connection details provided")
                return ActivityStatistics(processed_count=0, error_count=1)

            sql_client = self._get_client(connection_details)
            workflow_args["sql_client"] = sql_client
            workflow_args["database_info"] = {"database_name": connection_details.get("database")}
            logger.info(f"Connected to PostgreSQL database: {workflow_args['database_info']['database_name']}")
            return ActivityStatistics(processed_count=1, error_count=0)

        except Exception as e:
            logger.error(f"Failed to fetch database metadata: {str(e)}")
            return ActivityStatistics(processed_count=0, error_count=1)

    @observability(logger=logger, metrics=metrics, traces=traces)
    @activity.defn
    @auto_heartbeater
    async def fetch_schemas(
        self, workflow_args: Dict[str, Any]
    ) -> Optional[ActivityStatistics]:
        """Extract schema metadata from PostgreSQL."""
        try:
            database_name = workflow_args.get("database_info", {}).get("database_name", "default_schema")
            workflow_args["schema_info"] = {"schema_name": database_name}
            logger.info(f"Extracted schema metadata: {database_name}")
            return ActivityStatistics(processed_count=1, error_count=0)
        except Exception as e:
            logger.error(f"Failed to fetch schema metadata: {str(e)}")
            return ActivityStatistics(processed_count=0, error_count=1)

    @observability(logger=logger, metrics=metrics, traces=traces)
    @activity.defn
    @auto_heartbeater
    async def fetch_tables(
        self, workflow_args: Dict[str, Any]
    ) -> Optional[ActivityStatistics]:
        """Extract table metadata from PostgreSQL."""
        try:
            sql_client = workflow_args.get("sql_client")
            if not sql_client or not sql_client.engine:
                logger.error("SQL client not initialized")
                return ActivityStatistics(processed_count=0, error_count=1)

            query = """
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
            ORDER BY table_schema, table_name;
            """

            async with sql_client.engine.connect() as conn:
                result = await conn.fetch(query)
                tables = [{"schema_name": row["table_schema"], "table_name": row["table_name"]} for row in result]

            workflow_args["tables_info"] = tables
            logger.info(f"Extracted {len(tables)} tables from database")
            return ActivityStatistics(processed_count=len(tables), error_count=0)

        except Exception as e:
            logger.error(f"Failed to fetch tables: {str(e)}")
            return ActivityStatistics(processed_count=0, error_count=1)

    @observability(logger=logger, metrics=metrics, traces=traces)
    @activity.defn
    @auto_heartbeater
    async def fetch_columns(
        self, workflow_args: Dict[str, Any]
    ) -> Optional[ActivityStatistics]:
        """Extract column metadata from PostgreSQL tables."""
        try:
            sql_client = workflow_args.get("sql_client")
            tables_info = workflow_args.get("tables_info", [])

            if not sql_client or not tables_info:
                logger.error("Required data not found in workflow args")
                return ActivityStatistics(processed_count=0, error_count=1)

            columns_info = []
            total_columns = 0

            async with sql_client.engine.connect() as conn:
                for table in tables_info:
                    schema = table["schema_name"]
                    table_name = table["table_name"]
                    query = """
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns
                    WHERE table_schema = $1 AND table_name = $2
                    ORDER BY ordinal_position;
                    """
                    result = await conn.fetch(query, schema, table_name)
                    for idx, row in enumerate(result):
                        column_info = {
                            "schema_name": schema,
                            "table_name": table_name,
                            "column_name": row["column_name"],
                            "data_type": row["data_type"],
                            "is_nullable": row["is_nullable"],
                            "ordinal_position": idx + 1,
                        }
                        columns_info.append(column_info)
                        total_columns += 1

            workflow_args["columns_info"] = columns_info
            logger.info(f"Extracted {total_columns} columns metadata records")
            return ActivityStatistics(processed_count=total_columns, error_count=0)

        except Exception as e:
            logger.error(f"Failed to fetch column metadata: {str(e)}")
            return ActivityStatistics(processed_count=0, error_count=1)

    @activity.defn
    @observability(logger=logger, metrics=metrics, traces=traces)
    async def extract_metadata(self, workflow_args: dict):
        """Run all metadata extraction steps sequentially."""
        await self.fetch_databases(workflow_args)
        await self.fetch_schemas(workflow_args)
        await self.fetch_tables(workflow_args)
        await self.fetch_columns(workflow_args)
        return workflow_args

    @activity.defn
    @observability(logger=logger, metrics=metrics, traces=traces)
    async def transform_data(self, raw_metadata: dict):
        """Transform metadata if needed (placeholder)."""
        return raw_metadata

    @activity.defn
    async def load_config(self, workflow_id: str) -> dict:
        """Load connection details from config.json for the given workflow."""
        try:
            config_path = os.path.join(
                "local", "dapr", "objectstore", "persistent-artifacts",
                "apps", "default", "workflows", workflow_id, "config.json"
            )
            logger.info(f"Reading config.json from {config_path}")

            with open(config_path, "r", encoding="utf-8") as f:
                config_data = json.load(f)

            connection = config_data.get("connection")
            if not connection:
                raise ValueError("No 'connection' found in config.json")

            return connection

        except Exception as e:
            logger.error(f"Failed to read config.json: {e}")
            raise