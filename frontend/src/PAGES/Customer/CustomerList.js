import React, { useState, useEffect } from 'react';
import { Container, Card, Table, Button, Modal, Form, Badge, Alert } from 'react-bootstrap';
import { FaEdit, FaTrash, FaEye, FaUserPlus } from 'react-icons/fa';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function CustomerList() {
    const [customers, setCustomers] = useState([]);
    const [showModal, setShowModal] = useState(false);
    const [showDeleteModal, setShowDeleteModal] = useState(false);
    const [selectedCustomer, setSelectedCustomer] = useState(null);
    const [formData, setFormData] = useState({});
    const [loading, setLoading] = useState(true);
    const [searchTerm, setSearchTerm] = useState('');
    const [message, setMessage] = useState({ text: '', variant: '' });

    useEffect(() => {
        loadCustomers();
    }, []);

    const loadCustomers = async () => {
        try {
            const response = await axios.get(`${API_URL}/customers/`);
            setCustomers(response.data);
            setLoading(false);
        } catch (error) {
            console.error('Error loading customers:', error);
            setMessage({ text: 'Error loading customers', variant: 'danger' });
            setLoading(false);
        }
    };

    const handleEdit = (customer) => {
        setSelectedCustomer(customer);
        setFormData({
            full_name: customer.full_name || '',
            phone: customer.phone || '',
            address: customer.address || '',
            city: customer.city || ''
        });
        setShowModal(true);
    };

    const handleUpdate = async () => {
        try {
            await axios.put(`${API_URL}/customers/${selectedCustomer.id}`, formData);
            setMessage({ text: 'Customer updated successfully!', variant: 'success' });
            loadCustomers();
            setShowModal(false);
            setTimeout(() => setMessage({ text: '', variant: '' }), 3000);
        } catch (error) {
            setMessage({ text: 'Error updating customer', variant: 'danger' });
        }
    };

    const handleDelete = async () => {
        try {
            await axios.delete(`${API_URL}/customers/${selectedCustomer.id}`);
            setMessage({ text: 'Customer deleted successfully!', variant: 'success' });
            loadCustomers();
            setShowDeleteModal(false);
            setTimeout(() => setMessage({ text: '', variant: '' }), 3000);
        } catch (error) {
            setMessage({ text: 'Error deleting customer', variant: 'danger' });
        }
    };

    const filteredCustomers = customers.filter(customer =>
        customer.full_name?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        customer.username?.toLowerCase().includes(searchTerm.toLowerCase()) ||
        customer.email?.toLowerCase().includes(searchTerm.toLowerCase())
    );

    if (loading) return <div className="text-center mt-5">Loading customers...</div>;

    return (
        <Container fluid className="mt-4">
            <div className="d-flex justify-content-between align-items-center mb-4">
                <h2>👥 Customer Management</h2>
                <Button variant="primary" onClick={() => window.location.href = '/register'}>
                    <FaUserPlus /> Add New Customer
                </Button>
            </div>

            {message.text && (
                <Alert variant={message.variant} onClose={() => setMessage({ text: '', variant: '' })} dismissible>
                    {message.text}
                </Alert>
            )}

            <Card>
                <Card.Body>
                    <Form.Control
                        type="text"
                        placeholder="Search by name, username, or email..."
                        value={searchTerm}
                        onChange={(e) => setSearchTerm(e.target.value)}
                        className="mb-3"
                    />
                    
                    <Table striped hover responsive>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Username</th>
                                <th>Full Name</th>
                                <th>Email</th>
                                <th>Phone</th>
                                <th>Orders</th>
                                <th>Status</th>
                                <th>Joined</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {filteredCustomers.map((customer) => (
                                <tr key={customer.id}>
                                    <td>{customer.id}</td>
                                    <td>{customer.username}</td>
                                    <td>{customer.full_name || '-'}</td>
                                    <td>{customer.email}</td>
                                    <td>{customer.phone || '-'}</td>
                                    <td className="text-center">
                                        <Badge bg="info">{customer.orders_count || 0}</Badge>
                                    </td>
                                    <td>
                                        <Badge bg={customer.is_active ? 'success' : 'danger'}>
                                            {customer.is_active ? 'Active' : 'Inactive'}
                                        </Badge>
                                    </td>
                                    <td>{new Date(customer.created_at).toLocaleDateString()}</td>
                                    <td>
                                        <Button 
                                            variant="outline-info" 
                                            size="sm" 
                                            className="me-2"
                                            onClick={() => window.location.href = `/customer/${customer.id}/orders`}
                                        >
                                            <FaEye /> Orders
                                        </Button>
                                        <Button 
                                            variant="outline-warning" 
                                            size="sm" 
                                            className="me-2"
                                            onClick={() => handleEdit(customer)}
                                        >
                                            <FaEdit />
                                        </Button>
                                        <Button 
                                            variant="outline-danger" 
                                            size="sm"
                                            onClick={() => {
                                                setSelectedCustomer(customer);
                                                setShowDeleteModal(true);
                                            }}
                                        >
                                            <FaTrash />
                                        </Button>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </Table>
                    
                    {filteredCustomers.length === 0 && (
                        <p className="text-muted text-center">No customers found</p>
                    )}
                </Card.Body>
            </Card>

            {/* Edit Modal */}
            <Modal show={showModal} onHide={() => setShowModal(false)}>
                <Modal.Header closeButton>
                    <Modal.Title>Edit Customer - {selectedCustomer?.full_name}</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <Form>
                        <Form.Group className="mb-3">
                            <Form.Label>Full Name</Form.Label>
                            <Form.Control
                                type="text"
                                value={formData.full_name || ''}
                                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                            />
                        </Form.Group>
                        <Form.Group className="mb-3">
                            <Form.Label>Phone</Form.Label>
                            <Form.Control
                                type="text"
                                value={formData.phone || ''}
                                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                            />
                        </Form.Group>
                        <Form.Group className="mb-3">
                            <Form.Label>Address</Form.Label>
                            <Form.Control
                                as="textarea"
                                rows={2}
                                value={formData.address || ''}
                                onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                            />
                        </Form.Group>
                        <Form.Group className="mb-3">
                            <Form.Label>City</Form.Label>
                            <Form.Control
                                type="text"
                                value={formData.city || ''}
                                onChange={(e) => setFormData({ ...formData, city: e.target.value })}
                            />
                        </Form.Group>
                    </Form>
                </Modal.Body>
                <Modal.Footer>
                    <Button variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
                    <Button variant="primary" onClick={handleUpdate}>Save Changes</Button>
                </Modal.Footer>
            </Modal>

            {/* Delete Modal */}
            <Modal show={showDeleteModal} onHide={() => setShowDeleteModal(false)}>
                <Modal.Header closeButton>
                    <Modal.Title>Delete Customer</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    Are you sure you want to delete <strong>{selectedCustomer?.full_name}</strong>?
                    This action cannot be undone.
                </Modal.Body>
                <Modal.Footer>
                    <Button variant="secondary" onClick={() => setShowDeleteModal(false)}>Cancel</Button>
                    <Button variant="danger" onClick={handleDelete}>Delete</Button>
                </Modal.Footer>
            </Modal>
        </Container>
    );
}

export default CustomerList;