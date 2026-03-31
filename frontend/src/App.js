import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import 'bootstrap/dist/css/bootstrap.min.css';
import Dashboard from './PAGES/Dashboard';
import Inventory from './PAGES/Inventory';
import CustomerList from './PAGES/Customer/CustomerList';
import CustomerOrders from './PAGES/Customer/CustomerOrders';
import CustomerTransactions from './PAGES/Customer/CustomerTransactions';
import CustomerRegister from './PAGES/Customer/CustomerRegister';
import CustomerLogin from './PAGES/Customer/CustomerLogin';

function App() {
    const [isLoggedIn, setIsLoggedIn] = useState(false);
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        // Check if user is logged in
        const userData = localStorage.getItem('user');
        if (userData) {
            try {
                const parsedUser = JSON.parse(userData);
                setUser(parsedUser);
                setIsLoggedIn(true);
            } catch (error) {
                console.error('Error parsing user data:', error);
                localStorage.removeItem('user');
            }
        }
        setLoading(false);
    }, []);

    const handleLogout = () => {
        localStorage.removeItem('user');
        localStorage.removeItem('token');
        setIsLoggedIn(false);
        setUser(null);
        window.location.href = '/login';
    };

    // Don't render anything while checking login status
    if (loading) {
        return <div className="text-center mt-5">Loading...</div>;
    }

    return (
        <Router>
            <div className="container-fluid p-0">
                {/* Navigation Bar */}
                <nav className="navbar navbar-expand-lg navbar-dark bg-dark">
                    <div className="container-fluid">
                        <Link className="navbar-brand" to="/">
                            🖨️ Printing Shop
                        </Link>
                        <button 
                            className="navbar-toggler" 
                            type="button" 
                            data-bs-toggle="collapse" 
                            data-bs-target="#navbarNav"
                        >
                            <span className="navbar-toggler-icon"></span>
                        </button>
                        <div className="collapse navbar-collapse" id="navbarNav">
                            <ul className="navbar-nav me-auto">
                                {isLoggedIn && (
                                    <>
                                        <li className="nav-item">
                                            <Link className="nav-link" to="/">Dashboard</Link>
                                        </li>
                                        <li className="nav-item">
                                            <Link className="nav-link" to="/inventory">Inventory</Link>
                                        </li>
                                        <li className="nav-item">
                                            <Link className="nav-link" to="/customers">Customers</Link>
                                        </li>
                                    </>
                                )}
                            </ul>
                            <ul className="navbar-nav">
                                {isLoggedIn ? (
                                    <>
                                        <li className="nav-item">
                                            <span className="nav-link text-info">
                                                👋 Welcome, {user?.full_name || user?.username || 'User'}
                                            </span>
                                        </li>
                                        <li className="nav-item">
                                            <button 
                                                className="btn btn-outline-danger btn-sm ms-2" 
                                                onClick={handleLogout}
                                            >
                                                Logout
                                            </button>
                                        </li>
                                    </>
                                ) : (
                                    <li className="nav-item">
                                        <Link className="nav-link" to="/login">Login</Link>
                                    </li>
                                )}
                            </ul>
                        </div>
                    </div>
                </nav>
                
                {/* Main Content */}
                <div className="mt-4">
                    <Routes>
                        <Route path="/" element={<Dashboard />} />
                        <Route path="/inventory" element={<Inventory />} />
                        <Route path="/customers" element={<CustomerList />} />
                        <Route path="/customer/:customerId/orders" element={<CustomerOrders />} />
                        <Route path="/customer/:customerId/transactions" element={<CustomerTransactions />} />
                        <Route path="/register" element={<CustomerRegister />} />
                        <Route path="/login" element={<CustomerLogin />} />
                    </Routes>
                </div>
            </div>
        </Router>
    );
}

export default App;