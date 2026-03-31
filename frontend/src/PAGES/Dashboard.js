import React, { useState, useEffect } from 'react';
import { Container, Row, Col, Card, Table, Badge } from 'react-bootstrap';
import { getDashboardStats, getRecentOrders, getLowStockAlerts } from '../SERVICES/api';

function Dashboard() {
    const [stats, setStats] = useState({});
    const [recentOrders, setRecentOrders] = useState([]);
    const [lowStock, setLowStock] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadDashboard();
    }, []);

    const loadDashboard = async () => {
        try {
            const [statsRes, ordersRes, stockRes] = await Promise.all([
                getDashboardStats(),
                getRecentOrders(5),
                getLowStockAlerts()
            ]);
            
            setStats(statsRes.data);
            setRecentOrders(ordersRes.data);
            setLowStock(stockRes.data);
            setLoading(false);
        } catch (error) {
            console.error('Error loading dashboard:', error);
            setLoading(false);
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

    if (loading) return <div className="text-center mt-5">Loading Dashboard...</div>;

    return (
        <Container fluid className="mt-4">
            <h2 className="mb-4">📊 Dashboard</h2>
            
            {/* Stats Row */}
            <Row className="mb-4">
                <Col md={3}>
                    <Card className="bg-primary text-white">
                        <Card.Body>
                            <h5>Total Sales</h5>
                            <h2>₱{stats.total_sales?.toLocaleString() || 0}</h2>
                            <small>This month</small>
                        </Card.Body>
                    </Card>
                </Col>
                <Col md={3}>
                    <Card className="bg-success text-white">
                        <Card.Body>
                            <h5>Total Orders</h5>
                            <h2>{stats.total_orders || 0}</h2>
                            <small>This month</small>
                        </Card.Body>
                    </Card>
                </Col>
                <Col md={3}>
                    <Card className="bg-warning text-dark">
                        <Card.Body>
                            <h5>Pending Orders</h5>
                            <h2>{stats.pending_orders || 0}</h2>
                            <small>Need attention</small>
                        </Card.Body>
                    </Card>
                </Col>
                <Col md={3}>
                    <Card className="bg-danger text-white">
                        <Card.Body>
                            <h5>Low Stock</h5>
                            <h2>{stats.low_stock || 0}</h2>
                            <small>Items need restock</small>
                        </Card.Body>
                    </Card>
                </Col>
            </Row>
            
            {/* Second Stats Row */}
            <Row className="mb-4">
                <Col md={4}>
                    <Card>
                        <Card.Body>
                            <h5>Total Products</h5>
                            <h3>{stats.total_products || 0}</h3>
                        </Card.Body>
                    </Card>
                </Col>
                <Col md={4}>
                    <Card>
                        <Card.Body>
                            <h5>Total Customers</h5>
                            <h3>{stats.total_customers || 0}</h3>
                        </Card.Body>
                    </Card>
                </Col>
                <Col md={4}>
                    <Card>
                        <Card.Body>
                            <h5>Staff Members</h5>
                            <h3>{stats.total_staff || 0}</h3>
                        </Card.Body>
                    </Card>
                </Col>
            </Row>
            
            {/* Recent Orders & Low Stock */}
            <Row>
                <Col md={8}>
                    <Card>
                        <Card.Header>🕐 Recent Orders</Card.Header>
                        <Card.Body>
                            <Table striped hover>
                                <thead>
                                    <tr>
                                        <th>Order #</th>
                                        <th>Customer</th>
                                        <th>Total</th>
                                        <th>Status</th>
                                        <th>Date</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {recentOrders.map((order) => (
                                        <tr key={order.id}>
                                            <td>{order.order_number}</td>
                                            <td>{order.customer}</td>
                                            <td>₱{order.total?.toLocaleString()}</td>
                                            <td>{getStatusBadge(order.status)}</td>
                                            <td>{new Date(order.created_at).toLocaleDateString()}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </Table>
                        </Card.Body>
                    </Card>
                </Col>
                
                <Col md={4}>
                    <Card>
                        <Card.Header className="bg-danger text-white">
                            ⚠️ Low Stock Alerts
                        </Card.Header>
                        <Card.Body>
                            {lowStock.length === 0 ? (
                                <p className="text-muted">No low stock items</p>
                            ) : (
                                lowStock.map((item, idx) => (
                                    <div key={idx} className="mb-2 pb-2 border-bottom">
                                        <strong>{item.product_name}</strong>
                                        <div className="d-flex justify-content-between">
                                            <span>Stock: {item.current_stock}</span>
                                            <Badge bg={item.status === 'critical' ? 'danger' : 'warning'}>
                                                {item.status === 'critical' ? 'Critical' : 'Low'}
                                            </Badge>
                                        </div>
                                    </div>
                                ))
                            )}
                        </Card.Body>
                    </Card>
                </Col>
            </Row>
        </Container>
    );
}

export default Dashboard;
