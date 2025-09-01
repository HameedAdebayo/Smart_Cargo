// JavaScript Interactivity

// Example: Handle delete item button click
document.querySelectorAll('.bi bi-trash').forEach(button => {
    button.addEventListener('click', (event) => {
        const orderItem = event.target.closest('.order-item');
        if (orderItem) {
            orderItem.remove();
        }
    });
});

// Example: Handle action buttons
const actionButtons = document.querySelectorAll('.action-button');

actionButtons.forEach(button => {
    button.addEventListener('click', () => {
        alert(`${button.textContent} clicked!`);
    });
});
