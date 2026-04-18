document.addEventListener('DOMContentLoaded', async () => {
    const user = checkAuth('customer');
    if (!user) return;

    await loadServices();
    await loadBeauticians();

    const form = document.getElementById('booking-form');
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const serviceId = document.getElementById('service-select').value;
        const beauticianId = document.getElementById('beautician-select').value;
        const dateInput = document.getElementById('booking-date').value;
        const msgDiv = document.getElementById('booking-msg');

        msgDiv.style.color = 'black';
        msgDiv.textContent = 'Processing...';

        if (!serviceId || !beauticianId || !dateInput) {
            msgDiv.style.color = 'red';
            msgDiv.textContent = 'Please fill out all fields.';
            return;
        }

        // Format date to 'YYYY-MM-DD HH:MM:SS'
        // dateInput from datetime-local is like 'YYYY-MM-DDTHH:MM'
        const dateStr = dateInput.replace('T', ' ') + ':00';

        try {
            await apiCall('/bookings', 'POST', {
                user_id: user.id,
                beautician_id: parseInt(beauticianId),
                service_id: parseInt(serviceId),
                date: dateStr
            });
            
            msgDiv.style.color = 'green';
            msgDiv.textContent = 'Booking successful! Redirecting to Dashboard...';
            setTimeout(() => {
                window.location.href = 'dashboard.html';
            }, 2000);

        } catch (err) {
            msgDiv.style.color = 'red';
            msgDiv.textContent = 'Failed to book: ' + err.message;
        }
    });

    // Make datetime input default to minimum tomorrow
    const now = new Date();
    now.setDate(now.getDate() + 1);
    now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
    document.getElementById('booking-date').min = now.toISOString().slice(0,16);
});

async function loadServices() {
    try {
        const services = await apiCall('/services');
        const select = document.getElementById('service-select');
        services.forEach(s => {
            const opt = document.createElement('option');
            opt.value = s.id;
            opt.textContent = `${s.service_name} ($${s.price.toFixed(2)})`;
            select.appendChild(opt);
        });
    } catch (err) {
        console.error('Failed to load services', err);
    }
}

async function loadBeauticians() {
    try {
        const beauticians = await apiCall('/auth/beauticians');
        const select = document.getElementById('beautician-select');
        beauticians.forEach(b => {
            const opt = document.createElement('option');
            opt.value = b.id;
            opt.textContent = b.name;
            select.appendChild(opt);
        });
    } catch (err) {
        console.error('Failed to load beauticians', err);
    }
}
