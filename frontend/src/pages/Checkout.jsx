import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { FiCreditCard, FiCheck, FiLock } from 'react-icons/fi';
import API from '../api/axios';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import './Checkout.css';

const Checkout = () => {
  const { cart, fetchCart } = useCart();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [paymentSuccess, setPaymentSuccess] = useState(false);

  const [address, setAddress] = useState({ name: user?.name || '', street: '', city: '', state: '', zip_code: '', country: 'India', phone: '' });
  const [card, setCard] = useState({ card_number: '', card_holder: '', expiry_date: '', cvv: '' });

  useEffect(() => { fetchCart(); }, []);

  const formatPrice = (p) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(p);
  const tax = cart.total * 0.18;
  const grandTotal = cart.total + tax;

  const handleAddressSubmit = (e) => { e.preventDefault(); setStep(2); };

  const handlePayment = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      // Process payment
      const payRes = await API.post('/payment/process', { ...card, amount: grandTotal });
      if (!payRes.data.success) { toast.error(payRes.data.message); setLoading(false); return; }

      // Create order
      const orderData = {
        items: cart.items.map(item => ({ product_id: item.product_id, title: item.title, price: item.price, quantity: item.quantity, image: item.image })),
        shipping_address: address,
        payment_info: { method: 'card', card_last_four: card.card_number.slice(-4), transaction_id: payRes.data.transaction_id, status: 'completed' },
        total: grandTotal
      };
      await API.post('/orders', orderData);
      setPaymentSuccess(true);
      setStep(3);
      toast.success('Order placed successfully!');
    } catch (err) {
      toast.error('Payment failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  if (paymentSuccess) {
    return (
      <div className="page checkout-page">
        <div className="container">
          <div className="success-screen animate-scale-in">
            <div className="success-icon"><FiCheck /></div>
            <h1>Order Placed Successfully!</h1>
            <p>Your order has been confirmed. You'll receive a confirmation email shortly.</p>
            <div className="success-actions">
              <button className="btn btn-primary btn-lg" onClick={() => navigate('/orders')}>View Orders</button>
              <button className="btn btn-outline btn-lg" onClick={() => navigate('/products')}>Continue Shopping</button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="page checkout-page">
      <div className="container">
        <h1 className="page-title">Checkout</h1>
        
        <div className="checkout-steps">
          <div className={`step ${step >= 1 ? 'active' : ''} ${step > 1 ? 'completed' : ''}`}>
            <div className="step-num">{step > 1 ? <FiCheck /> : '1'}</div>
            <span>Shipping</span>
          </div>
          <div className="step-line"></div>
          <div className={`step ${step >= 2 ? 'active' : ''} ${step > 2 ? 'completed' : ''}`}>
            <div className="step-num">{step > 2 ? <FiCheck /> : '2'}</div>
            <span>Payment</span>
          </div>
          <div className="step-line"></div>
          <div className={`step ${step >= 3 ? 'active' : ''}`}>
            <div className="step-num">3</div>
            <span>Confirm</span>
          </div>
        </div>

        <div className="checkout-layout">
          <div className="checkout-form">
            {step === 1 && (
              <form className="card animate-fade-in" onSubmit={handleAddressSubmit} style={{ padding: 'var(--space-xl)' }}>
                <h2>Shipping Address</h2>
                <div className="form-row">
                  <div className="form-group"><label>Full Name</label><input className="form-input" value={address.name} onChange={e => setAddress({...address, name: e.target.value})} required /></div>
                  <div className="form-group"><label>Phone</label><input className="form-input" value={address.phone} onChange={e => setAddress({...address, phone: e.target.value})} required /></div>
                </div>
                <div className="form-group"><label>Street Address</label><input className="form-input" value={address.street} onChange={e => setAddress({...address, street: e.target.value})} required placeholder="123 Main St, Apt 4B" /></div>
                <div className="form-row">
                  <div className="form-group"><label>City</label><input className="form-input" value={address.city} onChange={e => setAddress({...address, city: e.target.value})} required /></div>
                  <div className="form-group"><label>State</label><input className="form-input" value={address.state} onChange={e => setAddress({...address, state: e.target.value})} required /></div>
                </div>
                <div className="form-row">
                  <div className="form-group"><label>ZIP Code</label><input className="form-input" value={address.zip_code} onChange={e => setAddress({...address, zip_code: e.target.value})} required /></div>
                  <div className="form-group"><label>Country</label><input className="form-input" value={address.country} onChange={e => setAddress({...address, country: e.target.value})} /></div>
                </div>
                <button type="submit" className="btn btn-primary btn-lg" style={{ width: '100%' }}>Continue to Payment</button>
              </form>
            )}

            {step === 2 && (
              <form className="card animate-fade-in" onSubmit={handlePayment} style={{ padding: 'var(--space-xl)' }}>
                <h2><FiCreditCard /> Payment Details</h2>
                <p className="payment-note"><FiLock /> This is a simulated payment. Any card details will work.</p>
                <div className="form-group"><label>Card Number</label><input className="form-input" placeholder="4111 1111 1111 1111" value={card.card_number} onChange={e => setCard({...card, card_number: e.target.value})} required /></div>
                <div className="form-group"><label>Card Holder</label><input className="form-input" placeholder="JOHN DOE" value={card.card_holder} onChange={e => setCard({...card, card_holder: e.target.value})} required /></div>
                <div className="form-row">
                  <div className="form-group"><label>Expiry Date</label><input className="form-input" placeholder="12/28" value={card.expiry_date} onChange={e => setCard({...card, expiry_date: e.target.value})} required /></div>
                  <div className="form-group"><label>CVV</label><input className="form-input" placeholder="123" value={card.cvv} onChange={e => setCard({...card, cvv: e.target.value})} required /></div>
                </div>
                <div className="payment-buttons">
                  <button type="button" className="btn btn-outline" onClick={() => setStep(1)}>Back</button>
                  <button type="submit" className="btn btn-primary btn-lg" disabled={loading} style={{ flex: 1 }}>
                    {loading ? 'Processing...' : `Pay ${formatPrice(grandTotal)}`}
                  </button>
                </div>
              </form>
            )}
          </div>

          <div className="checkout-summary card animate-slide-in">
            <h3>Order Summary</h3>
            <div className="checkout-items">
              {cart.items?.map(item => (
                <div key={item.product_id} className="checkout-item">
                  <img src={item.image || 'https://images.unsplash.com/photo-1579601332272-4cbd42f06b3a'} alt="" />
                  <div><p>{item.title}</p><span>Qty: {item.quantity}</span></div>
                  <span className="item-total">{formatPrice(item.price * item.quantity)}</span>
                </div>
              ))}
            </div>
            <div className="summary-divider"></div>
            <div className="summary-row"><span>Subtotal</span><span>{formatPrice(cart.total)}</span></div>
            <div className="summary-row"><span>Shipping</span><span className="free-text">FREE</span></div>
            <div className="summary-row"><span>Tax (18% GST)</span><span>{formatPrice(tax)}</span></div>
            <div className="summary-divider"></div>
            <div className="summary-row total"><span>Total</span><span>{formatPrice(grandTotal)}</span></div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Checkout;
