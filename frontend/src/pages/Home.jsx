import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import API from '../api/axios';
import ProductCard from '../components/ProductCard';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import toast from 'react-hot-toast';
import './Home.css';

const Home = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();
  const { addToCart } = useCart();

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const res = await API.get('/products?limit=12');
      setProducts(res.data.products || []);
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setLoading(false);
    }
  };

  const handleAddToCart = async (productId) => {
    if (!user) {
      toast.error('Please login to add items to cart');
      return;
    }
    const success = await addToCart(productId);
    if (success) toast.success('Added to cart');
    else toast.error('Failed to add to cart');
  };

  const collections = [
    { title: 'The Fall Collection', image: 'https://images.unsplash.com/photo-1490481651871-ab68de25d43d?q=80&w=800&auto=format&fit=crop', link: '/products?category=Fashion', className: 'large' },
    { title: 'Minimalist Tech', image: 'https://images.unsplash.com/photo-1546868871-7041f2a55e12?q=80&w=800&auto=format&fit=crop', link: '/products?category=Electronics', className: '' },
    { title: 'Modern Living', image: 'https://media.istockphoto.com/id/2077892760/photo/minimalist-living-room-interior-with-modern-fireplace-and-white-walls-interior-mockup-3d.jpg?s=612x612&w=0&k=20&c=YngddBAW5wUINAZC8bZTv2nUW2kjxK8I-_dfqSuOY4M=', link: '/products?category=Home', className: '' },
  ];

  return (
    <div className="page home-page">
      {/* Hero Section */}
      <div className="hero-section">
        <div className="hero-overlay"></div>
        <div className="hero-content">
          <div className="hero-subtitle">New Arrivals</div>
          <h1 className="hero-title">Redefining Everyday Luxury</h1>
          <Link to="/products" className="hero-btn">Shop The Collection</Link>
        </div>
      </div>
      
      {/* Asymmetrical Collections Grid */}
      <section className="collections-section">
        <div className="collections-grid">
          {collections.map((coll, i) => (
            <Link key={i} to={coll.link} className={`collection-card ${coll.className}`}>
              <img src={coll.image} alt={coll.title} className="collection-image" />
              <div className="collection-info">
                <h2 className="collection-title">{coll.title}</h2>
                <span className="collection-link">Discover Now</span>
              </div>
            </Link>
          ))}
        </div>
      </section>

      {/* Featured Products Strip */}
      <section className="product-strip">
        <div className="strip-header">
          <h2>Curated For You</h2>
          <Link to="/products" className="strip-link">View All</Link>
        </div>
        
        {loading ? (
          <div className="grid grid-4">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="skeleton" style={{ height: 400, borderRadius: 0, border: 'none' }}></div>
            ))}
          </div>
        ) : (
          <div className="grid grid-4">
            {products.slice(0, 4).map(product => (
              <ProductCard key={product.id} product={product} onAddToCart={handleAddToCart} />
            ))}
          </div>
        )}
      </section>
      
      {/* Secondary Products Strip */}
      <section className="product-strip">
        <div className="strip-header">
          <h2>Trending Edits</h2>
        </div>
        {!loading && (
          <div className="grid grid-4">
            {products.slice(4, 8).map(product => (
              <ProductCard key={product.id} product={product} onAddToCart={handleAddToCart} />
            ))}
          </div>
        )}
      </section>

      {/* Sign In Banner */}
      {!user && (
        <div className="luxury-signin">
          <h3>Elevate Your Experience</h3>
          <p>Sign in or create an account to access tailored recommendations, exclusive collections, and a personalized luxury shopping experience.</p>
          <div style={{ display: 'flex', gap: '16px', justifyContent: 'center' }}>
            <Link to="/login" className="btn btn-primary btn-lg" style={{ minWidth: '160px' }}>Sign In</Link>
            <Link to="/register" className="btn btn-outline btn-lg" style={{ minWidth: '160px' }}>Register</Link>
          </div>
        </div>
      )}
    </div>
  );
};

export default Home;
