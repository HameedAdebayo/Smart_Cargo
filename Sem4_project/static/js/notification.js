document.querySelectorAll('.edit-btn').forEach((button, index) => {
    button.addEventListener('click', () => {
        const row = button.closest('tr');
        const name = row.children[0].innerText;
        const email = row.children[1].innerText;
        const newName = prompt('Edit Name:', name);
        const newEmail = prompt('Edit Email:', email);
        if (newName) row.children[0].innerText = newName;
        if (newEmail) row.children[1].innerText = newEmail;
    });
});

document.querySelectorAll('.delete-btn').forEach((button, index) => {
    button.addEventListener('click', () => {
        if (confirm('Are you sure you want to delete this user?')) {
            const row = button.closest('tr');
            row.remove();
        }
    });
});