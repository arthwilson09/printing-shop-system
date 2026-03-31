import React, { useState, useEffect } from 'react';
import { Container, Card, Table, Badge } from 'react-bootstrap';
import { useParams } from 'react-router-dom';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function CustomerTransactions() {
    const { customerId } = useParams();
    const [transactions, setTransactions] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadTransactions();
    }, [customerId]);

    const loadTransactions = async () => {
        try {
            const response = await axios.get(`${API_URL}/customers/${customerId}/transactions`);
            setTransactions(response.data);
            setLoading(false);
        } catch (error) {
            console.error('Error loading transactions:', error);
            setLoading(false);
        }
    };

    const getTransactionBadge = (type) => {
        const variants = {
            order_placed: 'success',
            payment_made: 'info',
            design_uploaded: 'primary',
            order_cancelled: 'danger',
            refund: 'warning'
        };
        return <Badge bg={variants[type] || 'secondary'}>{type?.replace('_', ' ') || type}</Badge>;
    };

    if (loading) return <div className="text-center mt-5">Loading transactions...</div>;

    return (
        <Container fluid className="mt-4">
            <h2 className="mb-4">💰 Customer Transactions</h2>
            
            <Card>
                <Card.Body>
                    {transactions.length === 0 ? (
                        <p className="text-muted text-center">No transactions found</p>
                    ) : (
                        <Table striped hover responsive>
                            <thead>
                                <tr>
                                    <th>Date</th>
                                    <th>Type</th>
                                    <th>Amount</th>
                                    <th>Description</th>
                                </tr>
                            </thead>
                            <tbody>
                                {transactions.map((trans) => (
                                    <tr key={trans.id}>
                                        <td>{new Date(trans.created_at).toLocaleString()}</td>
                                        <td>{getTransactionBadge(trans.transaction_type)}</td>
                                        <td>
                                            {trans.amount > 0 ? `₱${trans.amount.toLocaleString()}` : '-'}
                                        </td>
                                        <td>{trans.description}</td>
                                    </tr>
                                ))}
                            </tbody>
                        </Table>
                    )}
                </Card.Body>
            </Card>
        </Container>
    );
}

export default CustomerTransactions;