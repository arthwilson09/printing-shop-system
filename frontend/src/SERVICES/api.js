import axios from 'axios';

const API_URL = 'http://localhost:8000';

const api = axios.create({
    baseURL: API_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Products
export const getProducts = () => api.get('/products');
export const getProduct = (id) => api.get(`/products/${id}`);
export const createProduct = (product) => api.post('/products', product);
export const updateProduct = (id, product) => api.put(`/products/${id}`, product);
export const deleteProduct = (id) => api.delete(`/products/${id}`);

// Inventory
export const getInventory = () => api.get('/inventory');
export const getLowStockAlerts = () => api.get('/inventory/alerts');
export const updateStock = (productId, data, type) => 
    api.post(`/inventory/${type}/${productId}?quantity=${data.quantity}&reason=${data.reason}`);
export const getInventoryTransactions = (productId) => 
    api.get(`/inventory/transactions/${productId}`);

// Dashboard
export const getDashboardStats = () => api.get('/dashboard/stats');
export const getRecentOrders = (limit = 10) => api.get(`/dashboard/recent-orders?limit=${limit}`);

// Orders
export const getOrders = () => api.get('/orders');
export const updateOrderStatus = (orderId, status) => 
    api.put(`/orders/${orderId}/status?status=${status}`);

export default api;