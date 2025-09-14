// State management for the multi-step form
let currentPage = 1;
const totalPages = 3;

function showPage(pageNumber) {
    // Hide all pages
    document.querySelectorAll('.page').forEach(page => page.style.display = 'none');
    // Deactivate all steps
    document.querySelectorAll('.step').forEach(step => step.classList.remove('active'));

    // Show the target page and activate the corresponding step
    document.getElementById(`page${pageNumber}`).style.display = 'block';
    const activeStep = document.querySelector(`.step[data-step="${pageNumber}"]`);
    if (activeStep) {
        activeStep.classList.add('active');
    }
    currentPage = pageNumber;
}

function nextPage() {
    if (currentPage < totalPages) {
        showPage(currentPage + 1);
    }
}

function previousPage() {
    if (currentPage > 1) {
        showPage(currentPage - 1);
    }
}

// Attach event listener to the "Run" button
document.getElementById('runWorkflowButton').addEventListener('click', runWorkflow);

// async function runWorkflow() {
//     // 1. Collect all the data from the form fields
//     const connection = {
//         host: document.getElementById('host').value,
//         port: parseInt(document.getElementById('port').value, 10),
//         user: document.getElementById('user').value,
//         // The SDK expects the password to be an object
//         password: {
//             "__atlan_secret_name": "my-postgres-password", // Using a placeholder secret name
//             "value": document.getElementById('password').value
//         },
//         database: document.getElementById('database').value,
//     };

//     const connectionName = document.getElementById('connectionName').value;

//     // 2. Structure the payload for the backend API
//     // The BaseSQLMetadataExtractionApplication expects this specific JSON structure
//     const payload = {
//         "extraction_config": {
//             "connection": {
//                 ...connection,
//                 "name": connectionName
//             }
//         }
//     };
//     console.log('Payload to be sent:', payload);
//     try {
//         // 3. Send the POST request to the backend
//         const response = await fetch('/workflows/v1/start', {
//             method: 'POST',
//             headers: { 'Content-Type': 'application/json' },
//             body: JSON.stringify(payload)
//         });

//         // 4. Handle the response
//         if (response.ok) {
//             showSuccessModal();
//         } else {
//             const error = await response.json();
//             alert(`hello to start workflow: ${error.detail || 'Unknown error'}`);
//         }
//     } catch (error) {
//         console.error('Error starting workflow:', error);
//         alert('An error occurred while trying to start the workflow.');
//     }
// }


async function runWorkflow() {
    const connectionName = document.getElementById("connectionName").value;
    // const dbType = document.getElementById("dbType").value;
    const host = document.getElementById("host").value;
    const port = parseInt(document.getElementById("port").value);
    const user = document.getElementById("user").value;
    const password = document.getElementById("password").value;
    const database = document.getElementById("database").value;

    // Flattened payload – no extraction_config wrapper
    const payload = {
        connection: {
            host,
            port,
            user,
            password: { "__atlan_secret_name": "my-postgres-password", value: password },
            database,
            name: connectionName
        }
    };

    try {
        const response = await fetch("/workflows/v1/start", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });

        const data = await response.json();
        console.log("Workflow started:", data);
        alert("Workflow started! Check logs for metadata extraction.");
    } catch (error) {
        console.error("Error starting workflow:", error);
        alert("Failed to start workflow.");
    }
}

function showSuccessModal() {
    const modal = document.getElementById('successModal');
    modal.style.display = 'flex';

    const dashboardLink = document.getElementById('dashboard-link');
    const host = window.env?.WORKFLOW_UI_HOST || 'localhost';
    const port = window.env?.WORKFLOW_UI_PORT || '8233';
    dashboardLink.href = `http://${host}:${port}/namespaces/default/workflows`;
}

/**
 * ADD THIS NEW FUNCTION
 * Hides the success modal and resets the run button.
 */
function closeModal() {
    const modal = document.getElementById('successModal');
    modal.style.display = 'none';

    // Reset the run button to its original state so it can be clicked again
    const runButton = document.getElementById('runWorkflowButton');
    runButton.disabled = false;
    runButton.textContent = 'Run';
}

// Set up all event listeners once the document is loaded
document.addEventListener('DOMContentLoaded', () => {
    showPage(1); // ✅ use existing function
    const runButton = document.getElementById('runWorkflowButton');
    if (runButton) {
        runButton.addEventListener('click', runWorkflow);
    }
});


// Initialize the form to show the first page
// document.addEventListener('DOMContentLoaded', () => {
//     showPage(1);
// });