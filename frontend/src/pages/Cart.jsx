import { useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import toast from 'react-hot-toast';
import './Cart.css';

const Cart = () => {
  const { cart, updateCartItem, removeFromCart, clearCart, fetchCart } = useCart();
  const navigate = useNavigate();

  useEffect(() => { fetchCart(); }, []);

  const formatPrice = (p) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(p);

  const handleQuantityChange = async (productId, newQty) => {
    if (newQty < 1) { await removeFromCart(productId); toast.success('Item removed'); return; }
    await updateCartItem(productId, newQty);
  };

  if (!cart.items || cart.items.length === 0) {
    return (
      
      <div className="page cart-page" style={{ backgroundColor: '#fcfcfc', minHeight: '100vh', padding: '20px' }}>
        <div style={{ padding: '20px' }}>
  
</div>
        <div className="container">
          <div className="empty-cart shopnex-luxury-card">
            <p style={{ fontSize: '48px', opacity: 0.2, marginBottom: '20px' }}>🛍️</p>
            <div className="empty-cart-content">
              <h2>Your ShopNex bag is empty</h2>
              <p>Discover our curated luxury collections and find something extraordinary.</p>
              <Link to="/products" className="shopnex-link" style={{ color: '#000', fontWeight: 'bold', textDecoration: 'underline' }}>Explore boutique</Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const totalItemsCount = cart.items.reduce((acc, item) => acc + item.quantity, 0);

  return (
    <div className="page cart-page" style={{ backgroundColor: '#fcfcfc', minHeight: '100vh', padding: '20px 0' }}>
      <div className="container">
        <div className="cart-layout">
          <div className="cart-items-container shopnex-luxury-card">
            <h2 className="luxury-title">Your Shopping Bag</h2>
            
            <div className="cart-items">
              {cart.items.map((item, idx) => (
                <div key={item.product_id} className="cart-item">
                  <Link to={`/products/${item.product_id}`} className="cart-item-image">
                    <img src={item.image || 'https://images.unsplash.com/photo-1579601332272-4cbd42f06b3a'} alt={item.title} />
                  </Link>
                  <div className="cart-item-info">
                    <Link to={`/products/${item.product_id}`} style={{ textDecoration: 'none' }}>
                      <h3>{item.title}</h3>
                    </Link>
                    <p className="stock-status">In Stock</p>
                    <p className="free-returns">Eligible for FREE Returns</p>
                    
                    <div className="cart-item-actions">
                      <select 
                        value={item.quantity} 
                        onChange={(e) => handleQuantityChange(item.product_id, parseInt(e.target.value))}
                        className="luxury-select"
                      >
                        {[...Array(10)].map((_, i) => (
                          <option key={i + 1} value={i + 1}>Qty: {i + 1}</option>
                        ))}
                      </select>
                      <button className="luxury-remove-btn" onClick={() => { removeFromCart(item.product_id); toast.success('Removed from cart'); }}>
                        Remove
                      </button>
                    </div>
                  </div>
                  <div className="cart-item-price">
                    {formatPrice(item.price)}
                  </div>
                </div>
              ))}
            </div>
            
            <div className="cart-subtotal">
              Subtotal ({totalItemsCount} items): <strong>{formatPrice(cart.total)}</strong>
            </div>
          </div>

          <div className="cart-summary shopnex-luxury-card">
            <div className="cart-summary-total">
              Total ({totalItemsCount} items): <strong>{formatPrice(cart.total)}</strong>
            </div>
            <div className="cart-summary-actions">
              <button className="luxury-button-primary" onClick={() => navigate('/checkout')}>
                Proceed to Checkout
              </button>
              <button className="luxury-button-outline" onClick={() => { clearCart(); toast.success('Cart cleared'); }}>
                Empty Bag
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Cart;
