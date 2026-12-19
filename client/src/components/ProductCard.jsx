import { Heart, ShoppingCart, Star } from "lucide-react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import api from "../api/client";
import { formatCurrency } from "../utils/currency";

export default function ProductCard({product}) {
  const {user} = useAuth(); const {add} = useCart(); const navigate = useNavigate();
  const requireUser = () => { if (!user) { navigate("/login"); return false; } return true; };
  const addCart = async () => { if (requireUser()) await add(product.id); };
  const wish = async () => { if (requireUser()) await api.post("/wishlist/", {product_id: product.id}).catch(()=>{}); };
  return <article className="product-card"><Link to={`/products/${product.id}`} className="product-image"><img src={product.image_url||"https://placehold.co/600x450?text=S%26F%20Apparel"} alt={product.name}/><span>{product.category_name}</span></Link><div className="product-body"><div className="rating"><Star size={15} fill="currentColor"/> {product.average_rating} <span>({product.review_count})</span></div><Link to={`/products/${product.id}`}><h3>{product.name}</h3></Link><div className="product-bottom"><strong>{formatCurrency(product.price)}</strong><div><button className="icon-button" onClick={wish} aria-label="Add to wishlist"><Heart size={18}/></button><button className="icon-button dark" onClick={addCart} disabled={!product.in_stock} aria-label="Add to cart"><ShoppingCart size={18}/></button></div></div></div></article>;
}
