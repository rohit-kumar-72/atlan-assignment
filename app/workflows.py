"""
SQL/DB Metadata Extraction Workflow for PostgreSQL.

This workflow orchestrates the process of extracting metadata
from a PostgreSQL database and transforming it.
"""

import json
from datetime import timedelta
from typing import Any, Dict, List, Callable

from app.activities import DBMetadataExtractionActivities
from application_sdk.workflows.metadata_extraction.sql import BaseSQLMetadataExtractionWorkflow
from temporalio import workflow
from temporalio.common import RetryPolicy
from application_sdk.observability.decorators.observability_decorator import (
    observability,
)

# Standard observability
from application_sdk.observability.logger_adaptor import get_logger
from application_sdk.observability.metrics_adaptor import get_metrics
from application_sdk.observability.traces_adaptor import get_traces

logger = get_logger(__name__)
workflow.logger = logger
metrics = get_metrics()
traces = get_traces()


@workflow.defn
class DBMetadataExtractionWorkflow(BaseSQLMetadataExtractionWorkflow):
    """
    Workflow for extracting PostgreSQL metadata.
    """

    @observability(logger=logger, metrics=metrics, traces=traces)
    @workflow.run
    async def run(self, workflow_config: Dict[str, Any]):
        """
        Executes the metadata extraction workflow.
        """
        retry_policy = RetryPolicy(maximum_attempts=3, backoff_coefficient=2.0)

        # Instantiate activities
        activities_instance = DBMetadataExtractionActivities()

        workflow.logger.info("Executing activity: extract_metadata...")

        # --- Extract metadata ---
        workflow.logger.info("8" * 80) 

        connection_details = None

        # 1. Try from workflow_config
        if workflow_config:
            connection_details = workflow_config.get("connection")

        # 2. If not present, call activity to load config.json
        if not connection_details:
            workflow_id = workflow_config.get("workflow_id") if workflow_config else ""
            connection_details = await workflow.execute_activity_method(
                activities_instance.load_config,
                workflow_id,
                retry_policy=retry_policy,
                start_to_close_timeout=timedelta(minutes=2),
            )
            
        raw_metadata_json = await workflow.execute_activity_method(
            activities_instance.extract_metadata,
            connection_details,
            retry_policy=retry_policy,
            start_to_close_timeout=timedelta(minutes=5),
        )

        workflow.logger.info("Executing activity: transform_data...")

        # --- Transform data ---
        await workflow.execute_activity_method(
            activities_instance.transform_data,
            raw_metadata_json,
            retry_policy=retry_policy,
            start_to_close_timeout=timedelta(minutes=5),
        )

        workflow.logger.info("Workflow completed successfully.")
        logger.info(f"Final extracted metadata: {json.dumps(raw_metadata_json, indent=2)}")
        return raw_metadata_json

    @staticmethod
    def get_activities(activities: DBMetadataExtractionActivities) -> List[Callable[..., Any]]:
        return [
            activities.get_workflow_args,
            activities.load_config,
            activities.extract_metadata,
            activities.transform_data,
        ]
