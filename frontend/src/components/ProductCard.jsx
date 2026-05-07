import { Link } from 'react-router-dom';
import './ProductCard.css';

const ProductCard = ({ product, onAddToCart }) => {
  const formatPrice = (price) => {
    return new Intl.NumberFormat('en-IN', { maximumFractionDigits: 0 }).format(price);
  };

  // Extract a faux brand or category to show above title
  const brandOrCategory = product.category || 'Collection';

  return (
    <div className="product-card">
      <Link to={`/products/${product.id}`} className="product-card-link">
        <div className="product-card-image">
          <img
            src={product.images?.[0] || 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=400'}
            alt={product.title}
            loading="lazy"
          />
        </div>
      </Link>
      
      <div className="product-card-body">
        <span className="product-brand">{brandOrCategory}</span>
        
        <Link to={`/products/${product.id}`} className="product-card-title-link">
          <h3 className="product-card-title">{product.title}</h3>
        </Link>
        
        <div className="product-card-price">
          ₹ {formatPrice(product.price)}
        </div>
        
        <button 
          className="btn-add-cart"
          onClick={(e) => { e.preventDefault(); onAddToCart?.(product.id); }}
        >
          Add to Bag
        </button>
      </div>
    </div>
  );
};

export default ProductCard;
