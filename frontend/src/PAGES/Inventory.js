import React, { useState, useEffect } from 'react';
import { Container, Card, Table, Button, Modal, Form, Badge } from 'react-bootstrap';
import { getInventory, updateStock, getInventoryTransactions } from '../SERVICES/api';
import { FaPlus, FaMinus, FaHistory } from 'react-icons/fa';

function Inventory() {
    const [inventory, setInventory] = useState([]);
    const [showModal, setShowModal] = useState(false);
    const [showHistoryModal, setShowHistoryModal] = useState(false);
    const [selectedProduct, setSelectedProduct] = useState(null);
    const [transactions, setTransactions] = useState([]);
    const [stockAction, setStockAction] = useState({ type: 'stock_in', quantity: 0, reason: '' });
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadInventory();
    }, []);

    const loadInventory = async () => {
        try {
            const response = await getInventory();
            setInventory(response.data);
            setLoading(false);
        } catch (error) {
            console.error('Error loading inventory:', error);
            setLoading(false);
        }
    };

    const handleStockUpdate = async () => {
        try {
            await updateStock(selectedProduct.product_id, {
                quantity: stockAction.quantity,
                reason: stockAction.reason
            }, stockAction.type);
            
            loadInventory();
            setShowModal(false);
            setStockAction({ type: 'stock_in', quantity: 0, reason: '' });
            alert('Stock updated successfully!');
        } catch (error) {
            console.error('Error updating stock:', error);
            alert('Failed to update stock');
        }
    };

    const handleViewHistory = async (product) => {
        try {
            const response = await getInventoryTransactions(product.product_id);
            setTransactions(response.data);
            setSelectedProduct(product);
            setShowHistoryModal(true);
        } catch (error) {
            console.error('Error loading transactions:', error);
        }
    };

    const getStockStatus = (quantity, reorderLevel) => {
        if (quantity <= 0) return { variant: 'danger', text: 'Out of Stock' };
        if (quantity <= reorderLevel / 2) return { variant: 'danger', text: 'Critical' };
        if (quantity <= reorderLevel) return { variant: 'warning', text: 'Low Stock' };
        return { variant: 'success', text: 'In Stock' };
    };

    if (loading) return <div className="text-center mt-5">Loading inventory...</div>;

    return (
        <Container fluid className="mt-4">
            <h2 className="mb-4">📦 Inventory Management</h2>
            
            <Card>
                <Card.Body>
                    <Table striped hover responsive>
                        <thead>
                            <tr>
                                <th>Product</th>
                                <th>Category</th>
                                <th>Current Stock</th>
                                <th>Status</th>
                                <th>Reorder Level</th>
                                <th>Max Level</th>
                                <th>Actions</th>
                            </tr>
                        </thead>
                        <tbody>
                            {inventory.map((item) => {
                                const status = getStockStatus(item.quantity, item.reorder_level);
                                return (
                                    <tr key={item.product_id}>
                                        <td><strong>{item.product_name}</strong></td>
                                        <td>{item.category}</td>
                                        <td className="text-center fw-bold">{item.quantity}</td>
                                        <td><Badge bg={status.variant}>{status.text}</Badge></td>
                                        <td>{item.reorder_level}</td>
                                        <td>{item.max_level}</td>
                                        <td>
                                            <Button 
                                                variant="outline-success" 
                                                size="sm" 
                                                className="me-2"
                                                onClick={() => {
                                                    setSelectedProduct(item);
                                                    setStockAction({ ...stockAction, type: 'stock_in' });
                                                    setShowModal(true);
                                                }}
                                            >
                                                <FaPlus /> Stock In
                                            </Button>
                                            <Button 
                                                variant="outline-warning" 
                                                size="sm" 
                                                className="me-2"
                                                onClick={() => {
                                                    setSelectedProduct(item);
                                                    setStockAction({ ...stockAction, type: 'stock_out' });
                                                    setShowModal(true);
                                                }}
                                            >
                                                <FaMinus /> Stock Out
                                            </Button>
                                            <Button 
                                                variant="outline-info" 
                                                size="sm"
                                                onClick={() => handleViewHistory(item)}
                                            >
                                                <FaHistory /> History
                                            </Button>
                                        </td>
                                    </tr>
                                );
                            })}
                        </tbody>
                    </Table>
                </Card.Body>
            </Card>
            
            {/* Stock Update Modal */}
            <Modal show={showModal} onHide={() => setShowModal(false)}>
                <Modal.Header closeButton>
                    <Modal.Title>
                        {stockAction.type === 'stock_in' ? '📥 Add Stock' : '📤 Remove Stock'} - {selectedProduct?.product_name}
                    </Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <Form>
                        <Form.Group className="mb-3">
                            <Form.Label>Quantity</Form.Label>
                            <Form.Control
                                type="number"
                                value={stockAction.quantity}
                                onChange={(e) => setStockAction({ ...stockAction, quantity: parseInt(e.target.value) })}
                                min="1"
                                required
                            />
                        </Form.Group>
                        <Form.Group className="mb-3">
                            <Form.Label>Reason</Form.Label>
                            <Form.Control
                                as="textarea"
                                rows={3}
                                value={stockAction.reason}
                                onChange={(e) => setStockAction({ ...stockAction, reason: e.target.value })}
                                placeholder={stockAction.type === 'stock_in' ? 'e.g., New shipment received' : 'e.g., Damaged items, Returns'}
                                required
                            />
                        </Form.Group>
                        <div className="alert alert-info">
                            Current stock: <strong>{selectedProduct?.quantity}</strong><br />
                            After update: <strong>{selectedProduct?.quantity + (stockAction.type === 'stock_in' ? stockAction.quantity : -stockAction.quantity)}</strong>
                        </div>
                    </Form>
                </Modal.Body>
                <Modal.Footer>
                    <Button variant="secondary" onClick={() => setShowModal(false)}>Cancel</Button>
                    <Button 
                        variant={stockAction.type === 'stock_in' ? 'success' : 'danger'}
                        onClick={handleStockUpdate}
                        disabled={!stockAction.quantity || stockAction.quantity <= 0 || !stockAction.reason}
                    >
                        {stockAction.type === 'stock_in' ? 'Add Stock' : 'Remove Stock'}
                    </Button>
                </Modal.Footer>
            </Modal>
            
            {/* Transaction History Modal */}
            <Modal show={showHistoryModal} onHide={() => setShowHistoryModal(false)} size="lg">
                <Modal.Header closeButton>
                    <Modal.Title>📜 Transaction History - {selectedProduct?.product_name}</Modal.Title>
                </Modal.Header>
                <Modal.Body>
                    <Table striped hover size="sm">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Type</th>
                                <th>Quantity</th>
                                <th>Previous</th>
                                <th>New</th>
                                <th>Reason</th>
                            </tr>
                        </thead>
                        <tbody>
                            {transactions.map((trans) => (
                                <tr key={trans.id}>
                                    <td>{new Date(trans.created_at).toLocaleString()}</td>
                                    <td>
                                        <Badge bg={trans.transaction_type === 'stock_in' ? 'success' : 'danger'}>
                                            {trans.transaction_type === 'stock_in' ? 'Stock In' : 'Stock Out'}
                                        </Badge>
                                    </td>
                                    <td>{trans.quantity}</td>
                                    <td>{trans.previous_quantity}</td>
                                    <td>{trans.new_quantity}</td>
                                    <td>{trans.reason}</td>
                                </tr>
                            ))}
                        </tbody>
                    </Table>
                </Modal.Body>
            </Modal>
        </Container>
    );
}

export default Inventory;
