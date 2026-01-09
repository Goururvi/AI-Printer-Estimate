const API_BASE = '';
const API_KEY_STORAGE = 'print_estimator_api_key';

function getApiKey() {
    return document.getElementById('apiKey').value;
}

function saveApiKey() {
    localStorage.setItem(API_KEY_STORAGE, document.getElementById('apiKey').value);
}

function loadApiKey() {
    const savedKey = localStorage.getItem(API_KEY_STORAGE);
    if (savedKey) {
        document.getElementById('apiKey').value = savedKey;
    }
}

document.getElementById('apiKey').addEventListener('change', saveApiKey);

async function apiRequest(endpoint, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        'X-API-Key': getApiKey(),
        ...options.headers
    };

    const response = await fetch(`${API_BASE}${endpoint}`, {
        ...options,
        headers
    });

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Request failed' }));
        throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
}

document.getElementById('orderForm').addEventListener('submit', async (e) => {
    e.preventDefault();

    const orderInput = document.getElementById('orderInput').value.trim();
    const customerEmail = document.getElementById('customerEmail').value.trim();
    const submitBtn = document.getElementById('submitBtn');

    if (!orderInput) {
        alert('Please enter an order description');
        return;
    }

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="loading"></span> Processing...';

    try {
        const payload = {
            raw_input: orderInput,
            input_type: 'text'
        };
        if (customerEmail) {
            payload.customer_email = customerEmail;
        }

        const order = await apiRequest('/orders/', {
            method: 'POST',
            body: JSON.stringify(payload)
        });

        displayResult(order);
        fetchOrders();
        fetchDashboardStats();
        document.getElementById('orderInput').value = '';
    } catch (error) {
        alert('Error: ' + error.message);
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Get Estimate';
    }
});

function displayResult(order) {
    const resultSection = document.getElementById('resultSection');
    const resultContent = document.getElementById('resultContent');

    resultSection.classList.remove('hidden');

    const specs = order.extracted_specs || {};
    const estimate = order.estimate || {};
    const breakdown = estimate.breakdown || {};

    resultContent.innerHTML = `
        <div class="raw-input">"${escapeHtml(order.raw_input)}"</div>

        <h3 style="margin-bottom: 10px;">Extracted Specifications</h3>
        <div class="specs-grid">
            <div class="spec-item">
                <label>Quantity</label>
                <span>${specs.quantity || 'N/A'}</span>
            </div>
            <div class="spec-item">
                <label>Size</label>
                <span>${specs.size || 'N/A'}</span>
            </div>
            <div class="spec-item">
                <label>Paper Type</label>
                <span>${specs.paper_type || 'N/A'}</span>
            </div>
            <div class="spec-item">
                <label>Color</label>
                <span>${formatColor(specs.color)}</span>
            </div>
            <div class="spec-item">
                <label>Finishing</label>
                <span>${specs.finishing ? specs.finishing.join(', ') : 'None'}</span>
            </div>
            <div class="spec-item">
                <label>Turnaround</label>
                <span>${specs.turnaround_days ? specs.turnaround_days + ' days' : 'Standard'}</span>
            </div>
        </div>

        <h3 style="margin-bottom: 10px;">Price Breakdown</h3>
        <div class="price-breakdown">
            <table>
                <tr>
                    <th>Item</th>
                    <th>Amount</th>
                </tr>
                <tr>
                    <td>Material Cost</td>
                    <td>$${formatPrice(breakdown.material_cost)}</td>
                </tr>
                <tr>
                    <td>Print Cost (${breakdown.print_method || 'digital'})</td>
                    <td>$${formatPrice(breakdown.print_cost)}</td>
                </tr>
                <tr>
                    <td>Setup Cost</td>
                    <td>$${formatPrice(breakdown.setup_cost)}</td>
                </tr>
                <tr>
                    <td>Finishing Cost</td>
                    <td>$${formatPrice(breakdown.finishing_cost)}</td>
                </tr>
                <tr>
                    <td>Subtotal</td>
                    <td>$${formatPrice(breakdown.subtotal)}</td>
                </tr>
                <tr>
                    <td>Margin (30%)</td>
                    <td>$${formatPrice(breakdown.margin)}</td>
                </tr>
                ${breakdown.rush_fee > 0 ? `
                <tr>
                    <td>Rush Fee</td>
                    <td>$${formatPrice(breakdown.rush_fee)}</td>
                </tr>
                ` : ''}
                <tr class="total-row">
                    <td>Total</td>
                    <td>$${formatPrice(estimate.total_price)}</td>
                </tr>
            </table>
        </div>

        <div class="validation-status ${estimate.is_valid ? 'valid' : 'invalid'}">
            ${estimate.is_valid
                ? '<strong>Valid Order</strong> - Ready for approval'
                : '<strong>Validation Issues</strong>'}
        </div>
        ${estimate.issues ? `
            <ul class="issues-list">
                ${estimate.issues.map(issue => `<li>${escapeHtml(issue)}</li>`).join('')}
            </ul>
        ` : ''}

        ${order.status === 'estimated' ? `
        <div class="result-actions">
            <button class="approve" onclick="approveOrder(${order.id}, true)">Approve Order</button>
            <button class="reject" onclick="approveOrder(${order.id}, false)">Reject Order</button>
        </div>
        ` : ''}
    `;

    resultSection.scrollIntoView({ behavior: 'smooth' });
}

async function fetchOrders() {
    const ordersTable = document.getElementById('ordersTable');

    try {
        const orders = await apiRequest('/orders/?limit=20');

        if (orders.length === 0) {
            ordersTable.innerHTML = '<div class="empty-state">No orders yet. Submit your first order above!</div>';
            return;
        }

        ordersTable.innerHTML = `
            <table class="orders-table">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Description</th>
                        <th>Status</th>
                        <th>Total</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    ${orders.map(order => `
                        <tr>
                            <td>#${order.id}</td>
                            <td>${truncate(order.raw_input, 40)}</td>
                            <td><span class="status-badge ${order.status}">${order.status}</span></td>
                            <td>${order.estimate ? '$' + formatPrice(order.estimate.total_price) : '-'}</td>
                            <td>
                                <button class="action-btn view" onclick="viewOrder(${order.id})">View</button>
                                ${order.status === 'estimated' ? `
                                    <button class="action-btn approve" onclick="approveOrder(${order.id}, true)">Approve</button>
                                    <button class="action-btn reject" onclick="approveOrder(${order.id}, false)">Reject</button>
                                ` : ''}
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (error) {
        ordersTable.innerHTML = `<div class="empty-state">Error loading orders: ${error.message}</div>`;
    }
}

async function viewOrder(orderId) {
    try {
        const order = await apiRequest(`/orders/${orderId}`);
        showOrderModal(order);
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

function showOrderModal(order) {
    const modal = document.getElementById('modal');
    const modalBody = document.getElementById('modalBody');

    const specs = order.extracted_specs || {};
    const estimate = order.estimate || {};
    const breakdown = estimate.breakdown || {};

    modalBody.innerHTML = `
        <h2 style="margin-bottom: 15px;">Order #${order.id}</h2>
        <p style="margin-bottom: 10px;"><strong>Status:</strong> <span class="status-badge ${order.status}">${order.status}</span></p>
        <p style="margin-bottom: 15px;"><strong>Created:</strong> ${new Date(order.created_at).toLocaleString()}</p>

        <div class="raw-input">"${escapeHtml(order.raw_input)}"</div>

        <h3 style="margin: 15px 0 10px;">Specifications</h3>
        <div class="specs-grid">
            <div class="spec-item">
                <label>Quantity</label>
                <span>${specs.quantity || 'N/A'}</span>
            </div>
            <div class="spec-item">
                <label>Size</label>
                <span>${specs.size || 'N/A'}</span>
            </div>
            <div class="spec-item">
                <label>Paper</label>
                <span>${specs.paper_type || 'N/A'}</span>
            </div>
            <div class="spec-item">
                <label>Color</label>
                <span>${formatColor(specs.color)}</span>
            </div>
        </div>

        ${estimate.total_price ? `
        <h3 style="margin: 15px 0 10px;">Estimate</h3>
        <div class="price-breakdown">
            <table>
                <tr><td>Material</td><td>$${formatPrice(breakdown.material_cost)}</td></tr>
                <tr><td>Print (${breakdown.print_method})</td><td>$${formatPrice(breakdown.print_cost)}</td></tr>
                <tr><td>Setup</td><td>$${formatPrice(breakdown.setup_cost)}</td></tr>
                <tr><td>Finishing</td><td>$${formatPrice(breakdown.finishing_cost)}</td></tr>
                ${breakdown.rush_fee > 0 ? `<tr><td>Rush Fee</td><td>$${formatPrice(breakdown.rush_fee)}</td></tr>` : ''}
                <tr class="total-row"><td>Total</td><td>$${formatPrice(estimate.total_price)}</td></tr>
            </table>
        </div>
        ` : ''}

        ${order.status === 'estimated' ? `
        <div class="result-actions" style="margin-top: 20px;">
            <button class="approve" onclick="approveOrder(${order.id}, true); closeModal();">Approve</button>
            <button class="reject" onclick="approveOrder(${order.id}, false); closeModal();">Reject</button>
        </div>
        ` : ''}
    `;

    modal.classList.remove('hidden');
}

function closeModal() {
    document.getElementById('modal').classList.add('hidden');
}

async function approveOrder(orderId, approved) {
    const action = approved ? 'approve' : 'reject';
    if (!confirm(`Are you sure you want to ${action} this order?`)) {
        return;
    }

    try {
        await apiRequest(`/orders/${orderId}/approve`, {
            method: 'POST',
            body: JSON.stringify({
                approved: approved,
                notes: approved ? 'Approved via web interface' : 'Rejected via web interface'
            })
        });

        alert(`Order ${approved ? 'approved' : 'rejected'} successfully!`);
        fetchOrders();
        fetchDashboardStats();

        // Update result section if visible
        const resultSection = document.getElementById('resultSection');
        if (!resultSection.classList.contains('hidden')) {
            const order = await apiRequest(`/orders/${orderId}`);
            displayResult(order);
        }
    } catch (error) {
        alert('Error: ' + error.message);
    }
}

// Utility functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatPrice(value) {
    return (value || 0).toFixed(2);
}

function formatColor(color) {
    if (!color) return 'N/A';
    return color === 'full_color' ? 'Full Color' : 'Black & White';
}

function truncate(text, length) {
    if (!text) return '';
    return text.length > length ? escapeHtml(text.substring(0, length)) + '...' : escapeHtml(text);
}

// Close modal on outside click
document.getElementById('modal').addEventListener('click', (e) => {
    if (e.target.id === 'modal') {
        closeModal();
    }
});

// Fetch dashboard stats
async function fetchDashboardStats() {
    try {
        const stats = await apiRequest('/dashboard/stats');

        document.getElementById('totalOrders').textContent = stats.total_orders;
        document.getElementById('totalRevenue').textContent = '$' + formatPrice(stats.total_revenue);
        document.getElementById('avgOrderValue').textContent = '$' + formatPrice(stats.avg_order_value);
        document.getElementById('ordersToday').textContent = stats.orders_today;

        document.getElementById('pendingCount').textContent = stats.pending_orders;
        document.getElementById('estimatedCount').textContent = stats.estimated_orders;
        document.getElementById('approvedCount').textContent = stats.approved_orders;
        document.getElementById('rejectedCount').textContent = stats.rejected_orders;
    } catch (error) {
        console.error('Failed to load dashboard stats:', error);
    }
}

// Load data on page load
document.addEventListener('DOMContentLoaded', () => {
    loadApiKey();
    fetchDashboardStats();
    fetchOrders();
});
