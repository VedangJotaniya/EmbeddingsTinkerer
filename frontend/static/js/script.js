document.addEventListener('DOMContentLoaded', () => {
    const vectorInputsDiv = document.getElementById('vector-inputs');
    const addRowBtn = document.getElementById('add-row-btn');
    const visualizeBtn = document.getElementById('visualize-btn');
    const equationInput = document.getElementById('equation-input');
    const plotArea = document.getElementById('plot-area');
    const messageArea = document.getElementById('message-area');

    // Function to add a new vector input row
    function addVectorRow() {
        const newRow = document.createElement('div');
        newRow.classList.add('vector-input-row');
        newRow.innerHTML = `
            <input type="text" class="vector-input" placeholder="e.g., 'Hello world', 'Another sentence'">
            <button class="remove-row-btn">Remove</button>
        `;
        vectorInputsDiv.appendChild(newRow);
        newRow.querySelector('.remove-row-btn').addEventListener('click', removeVectorRow);
    }

    // Function to remove a vector input row
    function removeVectorRow(event) {
        if (vectorInputsDiv.children.length > 1) { // Ensure at least one row remains
            event.target.closest('.vector-input-row').remove();
        } else {
            showMessage("Cannot remove the last vector input row.", "error");
        }
    }

    // Display messages to the user
    function showMessage(message, type = "info") {
        messageArea.textContent = message;
        messageArea.className = `message-area ${type}`;
        setTimeout(() => {
            messageArea.textContent = '';
            messageArea.className = 'message-area';
        }, 5000); // Clear message after 5 seconds
    }

    // Initial row
    addVectorRow();

    addRowBtn.addEventListener('click', addVectorRow);
    vectorInputsDiv.addEventListener('click', (event) => {
        if (event.target.classList.contains('remove-row-btn')) {
            removeVectorRow(event);
        }
    });

    visualizeBtn.addEventListener('click', async () => {
        const textInputs = document.querySelectorAll('.vector-input');
        const texts = Array.from(textInputs)
                           .map(input => input.value.trim())
                           .filter(value => value !== '');
        const equation = equationInput.value.trim();

        if (texts.length === 0) {
            showMessage("Please enter at least one text string.", "error");
            return;
        }

        console.log("Sending texts:", texts);
        console.log("Sending equation:", equation);

        try {
            const response = await fetch('/api/visualize', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ texts: texts, equation: equation }),
            });

            let result;
            try {
                result = await response.json();
                console.log("Backend response:", result); // Log the full response
            } catch (jsonError) {
                console.error("Error parsing JSON response:", jsonError);
                showMessage("Error: Could not parse server response.", "error");
                return;
            }

            if (response.ok) {
                const reducedVectors = result.reduced_vectors;
                const labels = result.labels; // Get labels from the backend
                const curvePoints = result.curve_points; // Get curve points from the backend

                if (!reducedVectors || reducedVectors.length === 0) {
                    showMessage("No data to visualize after processing.", "error");
                    return;
                }
                console.log("Reduced Vectors:", reducedVectors);
                console.log("Labels:", labels);
                console.log("Curve Points:", curvePoints);

                const x = reducedVectors.map(v => v[0]);
                const y = reducedVectors.map(v => v[1]);

                const trace1 = { // Trace for embeddings
                    x: x,
                    y: y,
                    mode: 'markers+text',
                    type: 'scatter',
                    marker: { size: 8 },
                    text: labels, // Use original texts as labels
                    textposition: 'top center',
                    textfont: { size: 10 },
                    hoverinfo: 'text' // Show text on hover
                };

                let traces = [trace1];

                if (curvePoints && curvePoints.length > 0) {
                    const curve_x = curvePoints.map(p => p.x);
                    const curve_y = curvePoints.map(p => p.y);

                    const trace2 = { // Trace for the curve
                        x: curve_x,
                        y: curve_y,
                        mode: 'lines',
                        type: 'scatter',
                        line: {
                            color: 'lightgrey',
                            width: 1
                        },
                        hoverinfo: 'none' // No hover info for the curve
                    };
                    traces.push(trace2);
                }

                const layout = {
                    title: 'Text Embedding Visualization (2D PCA Reduction)',
                    xaxis: { title: 'Principal Component 1' },
                    yaxis: { title: 'Principal Component 2' },
                    hovermode: 'closest'
                };

                Plotly.newPlot(plotArea, traces, layout);
                showMessage("Embeddings visualized successfully!", "info");

            } else {
                showMessage(`Error: ${result.error || 'Something went wrong.'}`, "error");
            }
        } catch (error) {
            console.error('Error:', error);
            showMessage(`Network error or server unreachable: ${error.message}`, "error");
        }
    });
});
