document.addEventListener('DOMContentLoaded', async () => {
    const user = checkAuth();
    if (!user) return;

    document.getElementById('welcome-message').textContent = `Welcome, ${user.name}`;

    if (user.role === 'customer') {
        document.getElementById('customer-view').classList.remove('hidden');
        document.getElementById('nav-book-link').classList.remove('hidden');
        await loadCustomerBookings(user.id);
    } else if (user.role === 'beautician') {
        document.getElementById('beautician-view').classList.remove('hidden');
        await loadBeauticianBookings(user.id);
    }
});

async function loadCustomerBookings(userId) {
    const container = document.getElementById('customer-bookings');
    try {
        const bookings = await apiCall(`/bookings/${userId}/customer`);
        
        if (bookings.length === 0) {
            container.innerHTML = '<p>You have no bookings yet.</p>';
            return;
        }

        container.innerHTML = bookings.map(b => `
            <div class="card">
                <h3>${b.service_name}</h3>
                <p><strong>Date:</strong> ${b.date}</p>
                <p><strong>Beautician:</strong> ${b.beautician_name}</p>
                <p><strong>Price:</strong> $${b.price.toFixed(2)}</p>
                <p class="mt-20"><span class="status-badge status-${b.status}">${b.status}</span></p>
                ${b.status === 'pending' || b.status === 'confirmed' ? 
                    `<button class="btn btn-danger mt-20" onclick="cancelBooking(${b.id}, 'customer')">Cancel</button>` 
                    : ''}
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = `<p style="color:red">Failed to load bookings: ${err.message}</p>`;
    }
}

async function loadBeauticianBookings(userId) {
    const container = document.getElementById('beautician-bookings');
    try {
        const bookings = await apiCall(`/bookings/${userId}/beautician`);
        
        if (bookings.length === 0) {
            container.innerHTML = '<p>You have no assigned bookings yet.</p>';
            return;
        }

        container.innerHTML = bookings.map(b => `
            <div class="card">
                <h3>${b.service_name}</h3>
                <p><strong>Date:</strong> ${b.date}</p>
                <p><strong>Customer:</strong> ${b.customer_name}</p>
                <p><strong>Price:</strong> $${b.price.toFixed(2)}</p>
                <p class="mt-20"><span class="status-badge status-${b.status}">${b.status}</span></p>
                
                <div class="mt-20" style="display: flex; gap: 10px; flex-wrap: wrap;">
                    ${b.status === 'pending' ? `<button class="btn" onclick="updateStatus(${b.id}, 'confirmed')">Confirm</button>` : ''}
                    ${b.status === 'confirmed' ? `<button class="btn btn-secondary" onclick="updateStatus(${b.id}, 'completed')">Mark Completed</button>` : ''}
                    ${b.status !== 'cancelled' && b.status !== 'completed' ? `<button class="btn btn-danger" onclick="cancelBooking(${b.id}, 'beautician')">Cancel</button>` : ''}
                </div>
            </div>
        `).join('');
    } catch (err) {
        container.innerHTML = `<p style="color:red">Failed to load bookings: ${err.message}</p>`;
    }
}

async function cancelBooking(bookingId, role) {
    if (!confirm('Are you sure you want to cancel this booking?')) return;
    
    try {
        await apiCall(`/bookings/${bookingId}`, 'DELETE');
        alert('Booking cancelled successfully.');
        // Reload
        const user = getCurrentUser();
        if (role === 'customer') await loadCustomerBookings(user.id);
        else await loadBeauticianBookings(user.id);
    } catch (err) {
        alert('Failed to cancel: ' + err.message);
    }
}

async function updateStatus(bookingId, status) {
    try {
        await apiCall(`/bookings/${bookingId}`, 'PUT', { status });
        alert(`Booking updated to ${status}.`);
        // Reload
        const user = getCurrentUser();
        await loadBeauticianBookings(user.id);
    } catch (err) {
        alert('Failed to update: ' + err.message);
    }
}
