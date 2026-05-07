import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import ChatBot from './components/ChatBot';
import Home from './pages/Home';
import Products from './pages/Products';
import ProductDetail from './pages/ProductDetail';
import Cart from './pages/Cart';
import Checkout from './pages/Checkout';
import Login from './pages/Login';
import Register from './pages/Register';
import Orders from './pages/Orders';
import Profile from './pages/Profile';
import SellerDashboard from './pages/seller/SellerDashboard';
import SellerProducts from './pages/seller/SellerProducts';
import AddProduct from './pages/seller/AddProduct';
import SellerOrders from './pages/seller/SellerOrders';
import AdminDashboard from './pages/admin/AdminDashboard';
import AdminTickets from './pages/admin/AdminTickets';
import LiveSupport from './pages/admin/LiveSupport';
import PredictionsDashboard from './pages/PredictionsDashboard';
import DemandForecastPage from './pages/DemandForecastPage';
import AnomalyPage from './pages/AnomalyPage';

function ProtectedRoute({ children, sellerOnly = false, adminOnly = false }) {
  const { user, loading } = useAuth();
  
  if (loading) return <div className="loading-page"><div className="spinner"></div></div>;
  if (!user) return <Navigate to="/login" />;
  if (sellerOnly && user.role !== 'seller') return <Navigate to="/" />;
  if (adminOnly && !['admin', 'seller'].includes(user.role)) return <Navigate to="/" />;
  
  return children;
}

function App() {
  return (
    <div className="app">
      <Navbar />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/products" element={<Products />} />
        <Route path="/products/:id" element={<ProductDetail />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        
        {/* Protected Routes */}
        <Route path="/cart" element={<ProtectedRoute><Cart /></ProtectedRoute>} />
        <Route path="/checkout" element={<ProtectedRoute><Checkout /></ProtectedRoute>} />
        <Route path="/orders" element={<ProtectedRoute><Orders /></ProtectedRoute>} />
        <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
        
        {/* Seller Routes */}
        <Route path="/seller" element={<ProtectedRoute sellerOnly><SellerDashboard /></ProtectedRoute>} />
        <Route path="/seller/products" element={<ProtectedRoute sellerOnly><SellerProducts /></ProtectedRoute>} />
        <Route path="/seller/products/add" element={<ProtectedRoute sellerOnly><SellerProducts /></ProtectedRoute>} />
        <Route path="/seller/orders" element={<ProtectedRoute sellerOnly><SellerOrders /></ProtectedRoute>} />
        
        {/* Admin Routes */}
        <Route path="/admin" element={<ProtectedRoute adminOnly><AdminDashboard /></ProtectedRoute>} />
        <Route path="/admin/tickets" element={<ProtectedRoute adminOnly><AdminTickets /></ProtectedRoute>} />
        <Route path="/admin/live-support" element={<ProtectedRoute adminOnly><LiveSupport /></ProtectedRoute>} />
        
        <Route path="/predictions" element={<DemandForecastPage />} />
        <Route path="/anomalies" element={<AnomalyPage />} />
        <Route path="/legacy-predictions" element={<PredictionsDashboard />} />
        
        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
      <Footer />
      <ChatBot />
    </div>
  );
}

export default App;
