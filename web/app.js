// Application State
let currentSymbol = "BTCUSDT";
let currentSide = "BUY";
let currentType = "MARKET";
let orderHistory = [];

// Initialize on DOM Load
document.addEventListener("DOMContentLoaded", () => {
    fetchPing();
    fetchPrices();
    fetchLogs();

    // Set auto-refresh intervals
    setInterval(fetchPing, 5000);
    setInterval(fetchPrices, 3000);
    setInterval(fetchLogs, 4000);
});

// Select Trading Pair Ticker
function selectSymbol(symbol) {
    currentSymbol = symbol;
    document.getElementById("symbol-input").value = symbol;
    document.getElementById("active-pair-label").innerText = symbol;

    document.querySelectorAll(".ticker-card").forEach(card => {
        if (card.dataset.symbol === symbol) {
            card.classList.add("active");
        } else {
            card.classList.remove("active");
        }
    });
}

// Select Order Side (BUY / SELL)
function setSide(side) {
    currentSide = side;
    const tabBuy = document.getElementById("tab-buy");
    const tabSell = document.getElementById("tab-sell");
    const submitBtn = document.getElementById("submit-btn");
    const btnText = document.getElementById("btn-text");

    if (side === "BUY") {
        tabBuy.classList.add("active");
        tabSell.classList.remove("active");
        submitBtn.className = "submit-order-btn buy-mode";
        btnText.innerText = `Execute BUY Order`;
    } else {
        tabSell.classList.add("active");
        tabBuy.classList.remove("active");
        submitBtn.className = "submit-order-btn sell-mode";
        btnText.innerText = `Execute SELL Order`;
    }
}

// Select Order Type (MARKET / LIMIT / STOP_LIMIT)
function setType(type) {
    currentType = type;
    document.querySelectorAll(".type-btn").forEach(btn => btn.classList.remove("active"));
    document.getElementById(`type-${type}`).classList.add("active");

    const priceGroup = document.getElementById("group-price");
    const stopPriceGroup = document.getElementById("group-stop-price");

    if (type === "MARKET") {
        priceGroup.classList.add("hidden");
        stopPriceGroup.classList.add("hidden");
    } else if (type === "LIMIT") {
        priceGroup.classList.remove("hidden");
        stopPriceGroup.classList.add("hidden");
    } else if (type === "STOP_LIMIT") {
        priceGroup.classList.remove("hidden");
        stopPriceGroup.classList.remove("hidden");
    }
}

// Set Preset Quantity Pill
function setPresetQty(qty) {
    document.getElementById("quantity-input").value = qty;
}

// Fetch Ping Status
async function fetchPing() {
    try {
        const res = await fetch("/api/ping");
        const data = await res.json();
        const indicator = document.getElementById("status-indicator");
        const statusText = document.getElementById("status-text");
        const serverTime = document.getElementById("server-time");

        if (data.status === "online") {
            indicator.className = "status-indicator online";
            statusText.innerText = "Testnet Connected";
            if (data.server_time) {
                const date = new Date(data.server_time);
                serverTime.innerText = `Server Time: ${date.toISOString().substr(11, 8)} UTC`;
            }
        } else {
            indicator.className = "status-indicator offline";
            statusText.innerText = "Disconnected";
        }
    } catch (e) {
        console.warn("Ping failed:", e);
    }
}

// Fetch Live Prices for Ticker Cards
async function fetchPrices() {
    const symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"];
    for (const sym of symbols) {
        try {
            const res = await fetch(`/api/ticker?symbol=${sym}`);
            if (res.ok) {
                const data = await res.json();
                const priceEl = document.getElementById(`price-${sym}`);
                if (priceEl && data.price) {
                    priceEl.innerText = `$${parseFloat(data.price).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
                }
            }
        } catch (e) {
            console.warn(`Price fetch failed for ${sym}:`, e);
        }
    }
}

// Fetch Terminal Logs
async function fetchLogs() {
    try {
        const res = await fetch("/api/logs");
        if (res.ok) {
            const data = await res.json();
            const terminal = document.getElementById("terminal-box");
            if (data.logs && data.logs.length > 0) {
                terminal.innerHTML = data.logs.map(line => {
                    let cls = "log-line info";
                    if (line.includes("[ERROR]") || line.includes("Exception")) cls = "log-line error";
                    if (line.includes("RESPONSE") || line.includes("SUCCESS")) cls = "log-line success";
                    return `<div class="${cls}">${escapeHtml(line)}</div>`;
                }).join("");
                terminal.scrollTop = terminal.scrollHeight;
            }
        }
    } catch (e) {
        console.warn("Log fetch failed:", e);
    }
}

// Handle Order Form Submission
async function handleOrderSubmit(event) {
    event.preventDefault();

    const symbol = document.getElementById("symbol-input").value.trim().toUpperCase();
    const quantity = parseFloat(document.getElementById("quantity-input").value);
    const priceVal = document.getElementById("price-input").value;
    const stopPriceVal = document.getElementById("stop-price-input").value;

    const price = priceVal ? parseFloat(priceVal) : null;
    const stop_price = stopPriceVal ? parseFloat(stopPriceVal) : null;

    const btn = document.getElementById("submit-btn");
    const spinner = document.getElementById("btn-spinner");
    const btnText = document.getElementById("btn-text");

    // UI Loading state
    btn.disabled = true;
    spinner.classList.remove("hidden");
    btnText.innerText = "Placing Order...";

    const payload = {
        symbol: symbol,
        side: currentSide,
        order_type: currentType,
        quantity: quantity,
        price: price,
        stop_price: stop_price
    };

    try {
        const res = await fetch("/api/orders", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (res.ok && data.success) {
            const order = data.order;
            addOrderToHistory(order);
            showToast(`Order #${order.orderId || 'SUCCESS'} placed! Status: ${order.status}`, "success");
            fetchLogs();
        } else {
            showToast(data.detail || data.message || "Order placement failed.", "error");
        }
    } catch (err) {
        showToast(`Network error: ${err.message}`, "error");
    } finally {
        btn.disabled = false;
        spinner.classList.add("hidden");
        btnText.innerText = `Execute ${currentSide} Order`;
    }
}

// Add Order to History Table
function addOrderToHistory(order) {
    orderHistory.unshift(order);

    const tbody = document.getElementById("orders-tbody");
    const emptyRow = document.getElementById("empty-history-row");
    if (emptyRow) emptyRow.remove();

    const timeStr = new Date().toLocaleTimeString();
    const sideClass = order.side === "BUY" ? "tag-buy" : "tag-sell";
    const statusClass = order.status === "FILLED" ? "status-filled" : "status-new";
    const displayPrice = order.avgPrice && order.avgPrice > 0 ? `$${parseFloat(order.avgPrice).toFixed(2)}` : (order.price ? `$${parseFloat(order.price).toFixed(2)}` : "MARKET");

    const rowHtml = `
        <tr>
            <td>${timeStr}</td>
            <td>${order.orderId || 'N/A'}</td>
            <td><strong>${order.symbol}</strong></td>
            <td class="${sideClass}">${order.side}</td>
            <td>${order.type}</td>
            <td>${order.origQty || order.quantity}</td>
            <td>${displayPrice}</td>
            <td class="${statusClass}">${order.status}</td>
        </tr>
    `;

    tbody.insertAdjacentHTML("afterbegin", rowHtml);
}

// Clear History Table
function clearHistory() {
    orderHistory = [];
    document.getElementById("orders-tbody").innerHTML = `
        <tr class="empty-row" id="empty-history-row">
            <td colspan="8">No orders placed during this session yet.</td>
        </tr>
    `;
}

// Toast Notifications
function showToast(message, type = "success") {
    const container = document.getElementById("toast-container");
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span>${type === 'success' ? '✓' : '✗'}</span>
        <div>${escapeHtml(message)}</div>
    `;

    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = "0";
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Utility: Escape HTML
function escapeHtml(str) {
    return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
