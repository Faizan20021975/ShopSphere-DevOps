import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import api from "../api/client";
import { useAuth } from "./AuthContext";

const CartContext = createContext(null);
export function CartProvider({children}) {
  const {user} = useAuth();
  const [items, setItems] = useState([]);
  const loadCart = useCallback(async () => { if (!user) return setItems([]); const {data} = await api.get("/cart/"); setItems(data); }, [user]);
  useEffect(() => { loadCart().catch(() => setItems([])); }, [loadCart]);
  const add = async (productId, quantity=1) => { await api.post("/cart/", {product_id: productId, quantity}); await loadCart(); };
  const update = async (id, quantity) => { await api.patch(`/cart/${id}/`, {quantity}); await loadCart(); };
  const remove = async (id) => { await api.delete(`/cart/${id}/`); await loadCart(); };
  const total = items.reduce((sum, item) => sum + Number(item.subtotal), 0);
  const count = items.reduce((sum, item) => sum + item.quantity, 0);
  const value = useMemo(() => ({items, add, update, remove, loadCart, total, count}), [items, total, count, loadCart]);
  return <CartContext.Provider value={value}>{children}</CartContext.Provider>;
}
export const useCart = () => useContext(CartContext);
