import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { FiFilter, FiX } from 'react-icons/fi';
import API from '../api/axios';
import ProductCard from '../components/ProductCard';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import toast from 'react-hot-toast';
import './Products.css';

const Products = () => {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [categories, setCategories] = useState([]);
  const [totalPages, setTotalPages] = useState(1);
  const [searchParams, setSearchParams] = useSearchParams();
  const [showFilters, setShowFilters] = useState(false);
  const { user } = useAuth();
  const { addToCart } = useCart();

  const currentCategory = searchParams.get('category') || '';
  const currentSearch = searchParams.get('search') || '';
  const currentSort = searchParams.get('sort') || 'newest';
  const currentPage = parseInt(searchParams.get('page') || '1');

  useEffect(() => {
    fetchProducts();
    fetchCategories();
  }, [searchParams]);

  const fetchProducts = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (currentCategory) params.set('category', currentCategory);
      if (currentSearch) params.set('search', currentSearch);
      params.set('sort', currentSort);
      params.set('page', currentPage);
      params.set('limit', '12');
      
      const res = await API.get(`/products?${params.toString()}`);
      setProducts(res.data.products || []);
      setTotalPages(res.data.pages || 1);
    } catch (err) {
      console.error('Failed to load products:', err);
    } finally {
      setLoading(false);
    }
  };

  const fetchCategories = async () => {
    try {
      const res = await API.get('/products/categories');
      setCategories(res.data.categories || []);
    } catch (err) {
      console.error('Failed to load categories:', err);
    }
  };

  const updateFilter = (key, value) => {
    const params = new URLSearchParams(searchParams);
    if (value) params.set(key, value);
    else params.delete(key);
    
    if (key !== 'page') {
      params.set('page', '1');
    }
    
    setSearchParams(params);
  };

  const handleAddToCart = async (productId) => {
    if (!user) { toast.error('Please login to add items to cart'); return; }
    const success = await addToCart(productId);
    if (success) toast.success('Added to cart!');
    else toast.error('Failed to add to cart');
  };

  return (
    <div className="page products-page">
      <div className="container">
        <div className="products-header">
          <div className="products-header-top">
            <h1>{currentSearch ? `Results for "${currentSearch}"` : 'All Categories'}</h1>
            <button className="mobile-filter-btn" onClick={() => setShowFilters(!showFilters)}>
              <FiFilter /> Filters
            </button>
          </div>
          {currentCategory && <p className="search-info">Viewing: {currentCategory}</p>}
        </div>

        <div className="products-layout">
          <aside className={`products-sidebar ${showFilters ? 'show' : ''}`}>
            <div className="sidebar-header">
              <h3>Filters</h3>
              <button className="sidebar-close" onClick={() => setShowFilters(false)}><FiX /></button>
            </div>

            <div className="filter-group">
              <h4>Category</h4>
              <button className={`filter-btn ${!currentCategory ? 'active' : ''}`} onClick={() => updateFilter('category', '')}>
                All Collections
              </button>
              {categories.map(cat => (
                <button key={cat} className={`filter-btn ${currentCategory === cat ? 'active' : ''}`} onClick={() => updateFilter('category', cat)}>
                  {cat}
                </button>
              ))}
            </div>

            <div className="filter-group">
              <h4>Sort By</h4>
              <button className={`filter-btn ${currentSort === 'newest' ? 'active' : ''}`} onClick={() => updateFilter('sort', 'newest')}>
                Newest Arrivals
              </button>
              <button className={`filter-btn ${currentSort === 'price_low' ? 'active' : ''}`} onClick={() => updateFilter('sort', 'price_low')}>
                Price: Low to High
              </button>
              <button className={`filter-btn ${currentSort === 'price_high' ? 'active' : ''}`} onClick={() => updateFilter('sort', 'price_high')}>
                Price: High to Low
              </button>
              <button className={`filter-btn ${currentSort === 'popular' ? 'active' : ''}`} onClick={() => updateFilter('sort', 'popular')}>
                Most Popular
              </button>
            </div>
          </aside>

          <main className="products-grid-area">
            {loading ? (
              <div className="grid grid-3">
                {[...Array(6)].map((_, i) => (
                  <div key={i} className="skeleton" style={{ height: 400, borderRadius: 0 }}></div>
                ))}
              </div>
            ) : products.length === 0 ? (
              <div className="empty-state">
                <p>No pieces found in this collection.</p>
                <button className="btn btn-outline" onClick={() => setSearchParams({})}>Clear Filters</button>
              </div>
            ) : (
              <>
                <div className="grid grid-3">
                  {products.map(p => (
                    <ProductCard key={p.id} product={p} onAddToCart={handleAddToCart} />
                  ))}
                </div>
                {totalPages > 1 && (
                  <div className="pagination">
                    {Array.from({ length: totalPages }, (_, i) => i + 1).map(page => (
                      <button
                        key={page}
                        className={`page-btn ${page === currentPage ? 'active' : ''}`}
                        onClick={() => updateFilter('page', page.toString())}
                      >{page}</button>
                    ))}
                  </div>
                )}
              </>
            )}
          </main>
        </div>
      </div>
    </div>
  );
};

export default Products;
