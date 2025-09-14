# app/main.py
"""
Main entry point for the SourceSense metadata extraction application.
"""
import asyncio

# Your application's specific components
from app.activities import DBMetadataExtractionActivities
from app.clients import DBClient
from app.transformer import DBAtlasTransformer
from app.workflows import DBMetadataExtractionWorkflow

# SDK components for building the application
from application_sdk.application.metadata_extraction.sql import (
    BaseSQLMetadataExtractionApplication,
)
from application_sdk.observability.decorators.observability_decorator import (
    observability,
)
from application_sdk.common.error_codes import ApiError
from application_sdk.observability.logger_adaptor import get_logger
from application_sdk.observability.metrics_adaptor import get_metrics
from application_sdk.observability.traces_adaptor import get_traces

logger = get_logger(__name__)
metrics = get_metrics()
traces = get_traces()

@observability(logger=logger, metrics=metrics, traces=traces)
async def main():
    """Initializes and runs the application."""
    try:
        # 1. Initialize the application with your custom classes
        application = BaseSQLMetadataExtractionApplication(
            name="sourcesense-atlan",
            client_class=DBClient,
            transformer_class=DBAtlasTransformer,
        )

        # 2. Set up the Temporal workflow and its related activities
        await application.setup_workflow(
            workflow_and_activities_classes=[
                (DBMetadataExtractionWorkflow, DBMetadataExtractionActivities)
            ],
        )

        # 3. Start the Temporal worker
        await application.start_worker()

        # 4. Set up the web server, linking it to your main workflow
        await application.setup_server(
            workflow_class=DBMetadataExtractionWorkflow,
        )

        # 5. Start the web server to receive requests
        await application.start_server()

    except ApiError:
        logger.error(f"{ApiError.SERVER_START_ERROR}", exc_info=True)
        raise
    except Exception as e:
        logger.error(f"An unexpected error occurred during application startup: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    asyncio.run(main())