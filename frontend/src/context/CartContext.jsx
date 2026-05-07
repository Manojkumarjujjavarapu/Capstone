import { createContext, useContext, useState, useEffect } from 'react';
import API from '../api/axios';
import { useAuth } from './AuthContext';

const CartContext = createContext();

export const useCart = () => useContext(CartContext);

export const CartProvider = ({ children }) => {
  const [cart, setCart] = useState({ items: [], total: 0 });
  const [cartCount, setCartCount] = useState(0);
  const { user } = useAuth();

  const fetchCart = async () => {
    try {
      const res = await API.get('/cart');
      setCart(res.data);
      setCartCount(res.data.items?.reduce((sum, item) => sum + item.quantity, 0) || 0);
    } catch (err) {
      console.error('Failed to fetch cart:', err);
    }
  };

  useEffect(() => {
    if (user) {
      fetchCart();
    } else {
      setCart({ items: [], total: 0 });
      setCartCount(0);
    }
  }, [user]);

  const addToCart = async (productId, quantity = 1) => {
    try {
      await API.post('/cart/add', { product_id: productId, quantity });
      await fetchCart();
      return true;
    } catch (err) {
      console.error('Failed to add to cart:', err);
      return false;
    }
  };

  const updateCartItem = async (productId, quantity) => {
    try {
      await API.put(`/cart/update/${productId}`, { quantity });
      await fetchCart();
    } catch (err) {
      console.error('Failed to update cart:', err);
    }
  };

  const removeFromCart = async (productId) => {
    try {
      await API.delete(`/cart/remove/${productId}`);
      await fetchCart();
    } catch (err) {
      console.error('Failed to remove from cart:', err);
    }
  };

  const clearCart = async () => {
    try {
      await API.delete('/cart/clear');
      setCart({ items: [], total: 0 });
      setCartCount(0);
    } catch (err) {
      console.error('Failed to clear cart:', err);
    }
  };

  return (
    <CartContext.Provider value={{ cart, cartCount, addToCart, updateCartItem, removeFromCart, clearCart, fetchCart }}>
      {children}
    </CartContext.Provider>
  );
};
