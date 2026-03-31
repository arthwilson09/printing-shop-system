import React, { useState } from 'react';
import { Container, Row, Col, Card, Form, Button, Alert } from 'react-bootstrap';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const API_URL = 'http://localhost:8000';

function CustomerLogin() {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({
        username: '',
        password: ''
    });
    const [loading, setLoading] = useState(false);
    const [message, setMessage] = useState({ text: '', variant: '' });

    const handleChange = (e) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value
        });
    };

    const handleSubmit = async (e) => {
        e.preventDefault();
        setLoading(true);
        
        try {
            const response = await axios.post(`${API_URL}/customers/login`, {
                username: formData.username,
                password: formData.password
            });
            
            if (response.data) {
                // Save user data to localStorage
                localStorage.setItem('user', JSON.stringify(response.data));
                setMessage({ text: 'Login successful! Redirecting...', variant: 'success' });
                setTimeout(() => {
                    window.location.href = '/';
                }, 1500);
            }
        } catch (error) {
            console.error('Login error:', error);
            setMessage({ 
                text: error.response?.data?.detail || 'Invalid credentials. Please try again.', 
                variant: 'danger' 
            });
        } finally {
            setLoading(false);
        }
    };

    return (
        <Container className="mt-5">
            <Row className="justify-content-center">
                <Col md={5}>
                    <Card>
                        <Card.Header as="h4" className="text-center bg-primary text-white">
                            Customer Login
                        </Card.Header>
                        <Card.Body>
                            {message.text && (
                                <Alert variant={message.variant} onClose={() => setMessage({ text: '', variant: '' })} dismissible>
                                    {message.text}
                                </Alert>
                            )}
                            
                            <Form onSubmit={handleSubmit}>
                                <Form.Group className="mb-3">
                                    <Form.Label>Username or Email</Form.Label>
                                    <Form.Control
                                        type="text"
                                        name="username"
                                        value={formData.username}
                                        onChange={handleChange}
                                        placeholder="Enter your username or email"
                                        required
                                    />
                                </Form.Group>
                                
                                <Form.Group className="mb-3">
                                    <Form.Label>Password</Form.Label>
                                    <Form.Control
                                        type="password"
                                        name="password"
                                        value={formData.password}
                                        onChange={handleChange}
                                        placeholder="Enter your password"
                                        required
                                    />
                                </Form.Group>
                                
                                <Button variant="primary" type="submit" disabled={loading} className="w-100">
                                    {loading ? 'Logging in...' : 'Login'}
                                </Button>
                                
                                <div className="text-center mt-3">
                                    <small>
                                        Don't have an account? <a href="/register">Register here</a>
                                    </small>
                                </div>
                            </Form>
                        </Card.Body>
                    </Card>
                </Col>
            </Row>
        </Container>
    );
}

export default CustomerLogin;