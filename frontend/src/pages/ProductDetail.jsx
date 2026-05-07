import { useState, useEffect } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import { FiShoppingCart, FiHeart, FiStar, FiMinus, FiPlus, FiChevronLeft, FiTruck, FiShield, FiRefreshCw } from 'react-icons/fi';
import API from '../api/axios';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import toast from 'react-hot-toast';
import './ProductDetail.css';

const ProductDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedImage, setSelectedImage] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const { user } = useAuth();
  const { addToCart } = useCart();

  useEffect(() => {
    fetchProduct();
  }, [id]);

  const fetchProduct = async () => {
    setLoading(true);
    try {
      const res = await API.get(`/products/${id}`);
      setProduct(res.data);
    } catch (err) {
      toast.error('Product not found');
      navigate('/products');
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async () => {
    if (!user) { toast.error('Please login to add items to cart'); navigate('/login'); return; }
    const success = await addToCart(product.id, quantity);
    if (success) toast.success('Added to cart!');
    else toast.error('Failed to add to cart');
  };

  const handleBuyNow = async () => {
    if (!user) { toast.error('Please login to buy'); navigate('/login'); return; }
    const success = await addToCart(product.id, quantity);
    if (success) navigate('/cart');
  };

  const formatPrice = (price) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(price);

  if (loading) return <div className="page loading-page"><div className="spinner"></div></div>;
  if (!product) return null;

  const discount = product.compare_price ? Math.round(((product.compare_price - product.price) / product.compare_price) * 100) : 0;

  return (
    <div className="page product-detail-page">
      <div className="container">
        <button className="back-btn" onClick={() => navigate(-1)}><FiChevronLeft /> Back</button>
        
        <div className="product-detail-grid">
          <div className="product-images animate-fade-in">
            <div className="main-image">
              <img src={product.images?.[selectedImage] || 'https://images.unsplash.com/photo-1548036328-c9fa89d128fa'} alt={product.title} />
              {discount > 0 && <span className="detail-badge">-{discount}% OFF</span>}
            </div>
            {product.images?.length > 1 && (
              <div className="image-thumbs">
                {product.images.map((img, i) => (
                  <button key={i} className={`thumb ${i === selectedImage ? 'active' : ''}`} onClick={() => setSelectedImage(i)}>
                    <img src={img} alt="" />
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="product-info animate-fade-in delay-1">
            <span className="product-category-badge">{product.category}</span>
            <h1>{product.title}</h1>
            
            <div className="product-rating-row">
              <div className="stars">
                {[1,2,3,4,5].map(s => <FiStar key={s} className={s <= Math.round(product.avg_rating) ? 'star-filled' : 'empty'} style={s <= Math.round(product.avg_rating) ? {fill: 'var(--warning)'} : {}} />)}
              </div>
              <span>{product.avg_rating} ({product.num_reviews} reviews)</span>
            </div>

            <div className="product-price-section">
              <span className="detail-price">{formatPrice(product.price)}</span>
              {product.compare_price && <span className="detail-original">{formatPrice(product.compare_price)}</span>}
              {discount > 0 && <span className="discount-badge">{discount}% OFF</span>}
            </div>

            <p className="product-description">{product.description}</p>

            {product.brand && <div className="product-meta"><strong>Brand:</strong> {product.brand}</div>}
            <div className="product-meta"><strong>In Stock:</strong> <span className={product.stock > 0 ? 'in-stock' : 'out-of-stock'}>{product.stock > 0 ? `${product.stock} available` : 'Out of Stock'}</span></div>

            {product.stock > 0 && (
              <>
                <div className="quantity-selector">
                  <span>Quantity:</span>
                  <div className="qty-controls">
                    <button onClick={() => setQuantity(Math.max(1, quantity - 1))}><FiMinus /></button>
                    <span>{quantity}</span>
                    <button onClick={() => setQuantity(Math.min(product.stock, quantity + 1))}><FiPlus /></button>
                  </div>
                </div>

                <div className="product-actions">
                  <button className="btn btn-primary btn-lg" onClick={handleAddToCart}><FiShoppingCart /> Add to Cart</button>
                  <button className="btn btn-accent btn-lg" onClick={handleBuyNow}>Buy Now</button>
                  <button className="btn btn-outline btn-icon"><FiHeart /></button>
                </div>
              </>
            )}

            <div className="product-promises">
              <div className="promise"><FiTruck /> Free Delivery</div>
              <div className="promise"><FiShield /> 1 Year Warranty</div>
              <div className="promise"><FiRefreshCw /> 30 Day Returns</div>
            </div>
          </div>
        </div>

        {/* Specs */}
        {product.specifications && Object.keys(product.specifications).length > 0 && (
          <div className="specs-section card animate-fade-in-up">
            <h2>Specifications</h2>
            <div className="specs-table">
              {Object.entries(product.specifications).map(([key, val]) => (
                <div key={key} className="spec-row">
                  <span className="spec-key">{key}</span>
                  <span className="spec-val">{val}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Reviews */}
        {product.reviews?.length > 0 && (
          <div className="reviews-section animate-fade-in-up">
            <h2>Customer Reviews ({product.num_reviews})</h2>
            <div className="reviews-list">
              {product.reviews.map((review, i) => (
                <div key={i} className="review-card card">
                  <div className="review-header">
                    <div className="review-avatar">{review.user_name?.charAt(0)}</div>
                    <div>
                      <strong>{review.user_name}</strong>
                      <div className="stars" style={{ fontSize: '0.8rem' }}>
                        {[1,2,3,4,5].map(s => <FiStar key={s} className={s <= review.rating ? 'star-filled' : 'empty'} style={s <= review.rating ? {fill: 'var(--warning)'} : {}} />)}
                      </div>
                    </div>
                  </div>
                  <p>{review.comment}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ProductDetail;
