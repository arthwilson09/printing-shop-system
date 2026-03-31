import React, { useState, useEffect } from 'react';
import { Container, Card, Table, Badge, Button, Modal } from 'react-bootstrap';
import { useParams } from 'react-router-dom';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function CustomerOrders() {
    const { customerId } = useParams();
    const [orders, setOrders] = useState([]);
    const [selectedOrder, setSelectedOrder] = useState(null);
    const [showDetailsModal, setShowDetailsModal] = useState(false);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadOrders();
    }, [customerId]);

    const loadOrders = async () => {
        try {
            const response = await axios.get(`${API_URL}/customers/${customerId}/orders`);
            setOrders(response.data);
            setLoading(false);
        } catch (error) {
            console.error('Error loading orders:', error);
            setLoading(false);
        }
    };

    const viewOrderDetails = async (orderId) => {
        try {
            const response = await axios.get(`${API_URL}/customers/${customerId}/order/${orderId}`);
            setSelectedOrder(response.data);
            setShowDetailsModal(true);
        } catch (error) {
            console.error('Error loading order details:', error);
        }
    };

    const getStatusBadge = (status) => {
        const variants = {
            pending: 'warning',
            processing: 'info',
            printing: 'primary',
            shipped: 'secondary',
            delivered: 'success',
            cancelled: 'danger'
        };
        return <Badge bg={variants[status] || 'secondary'}>{status}</Badge>;
    };

    const getPaymentBadge = (status) => {
        return status === 'paid' ? 
            <Badge bg="success">Paid</Badge> : 
            <Badge bg="danger">Unpaid</Badge>;
    };

    if (loading) return <div className="text-center mt-5">Loading orders...</div>;

    return (
        <Container fluid className="mt-4">
            <h2 className="mb-4">📦 Customer Orders</h2>
            
            <Card>
                <Card.Body>
                    {orders.length === 0 ? (
                        <p className="text-muted text-center">No orders found for this customer</p>
                    ) : (
                        <Table striped hover responsive>
                            <thead>
                                <tr>
                                    <th>Order #</th>
                                    <th>Date</th>
                                    <th>Items</th>
                                    <th>Total</th>
                                    <th>Status</th>
                                    <th>Payment</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                {orders.map((order) => (
                                    <tr key={order.id}>
                                        <td>{order.order_number}</td>
                                        <td>{new Date(order.created_at).toLocaleDateString()}</td>
                                        <td className="text-center">{order.items_count}</td>
                                        <td>₱{order.final_amount?.toLocaleString()}</td>
                                        <td>{getStatusBadge(order.status)}</td>
                                        <td>{getPaymentBadge(order.payment_status)}</td>
                                        <td>
                                            <Button 
                                                variant="outline-info" 
                                                size="sm"
                                                onClick={() => viewOrderDetails(order.id)}
                                            >
                                                View Details
                                            </Button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </Table>
                    )}
                </Card.Body>
            </Card>

            {/* Order Details Modal */}
            <Modal show={showDetailsModal} onHide={() => setShowDetailsModal(false)} size="lg">
                <Modal.Header closeButton>
                    <Modal.Title>Order Details - {selectedOrder?.order?.order_number}</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    {selectedOrder && (
                        <>
                            <div className="mb-4">
                                <h5>Order Information</h5>
                                <p><strong>Status:</strong> {getStatusBadge(selectedOrder.order.status)}</p>
                                <p><strong>Payment Status:</strong> {getPaymentBadge(selectedOrder.order.payment_status)}</p>
                                <p><strong>Total Amount:</strong> ₱{selectedOrder.order.final_amount?.toLocaleString()}</p>
                                <p><strong>Shipping Address:</strong> {selectedOrder.order.shipping_address}</p>
                                {selectedOrder.order.tracking_number && (
                                    <p><strong>Tracking #:</strong> {selectedOrder.order.tracking_number}</p>
                                )}
                            </div>
                            
                            <h5>Items</h5>
                            <Table striped size="sm">
                                <thead>
                                    <tr>
                                        <th>Product</th>
                                        <th>Quantity</th>
                                        <th>Price</th>
                                        <th>Subtotal</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {selectedOrder.items?.map((item) => (
                                        <tr key={item.id}>
                                            <td>
                                                {item.product_name}
                                                {item.is_custom_design && (
                                                    <Badge bg="info" className="ms-2">Custom Design</Badge>
                                                )}
                                            </td>
                                            <td>{item.quantity}</td>
                                            <td>₱{item.price}</td>
                                            <td>₱{item.subtotal}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </Table>
                        </>
                    )}
                </Modal.Body>
                <Modal.Footer>
                    <Button variant="secondary" onClick={() => setShowDetailsModal(false)}>Close</Button>
                </Modal.Footer>
            </Modal>
        </Container>
    );
}

export default CustomerOrders;