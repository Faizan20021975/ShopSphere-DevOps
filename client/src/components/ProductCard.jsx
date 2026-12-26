import { Heart, ShoppingCart, Star, Trash2 } from "lucide-react";
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import api, { errorMessage } from "../api/client";

export default function ProductCard({product, onRemoveWishlist}) {
  const {user} = useAuth();
  const {add} = useCart();
  const navigate = useNavigate();
  const [feedback, setFeedback] = useState(null);
  const requireUser = () => { if (!user) { navigate("/login"); return false; } return true; };
  const addCart = async () => {
    if (!requireUser()) return;
    setFeedback(null);
    try {
      await add(product.id);
      setFeedback({type: "notice", text: "Added to cart."});
    } catch (err) {
      setFeedback({type: "error", text: errorMessage(err)});
    }
  };
  const wish = async () => {
    if (!requireUser()) return;
    setFeedback(null);
    try {
      const response = await api.post("/wishlist/", {product_id: product.id});
      setFeedback({
        type: "notice",
        text: response.status === 200 ? "Already in wishlist." : "Saved to wishlist.",
      });
    } catch (err) {
      setFeedback({type: "error", text: errorMessage(err)});
    }
  };
  const removeWish = async () => {
    setFeedback(null);
    try {
      await onRemoveWishlist(product.id);
    } catch (err) {
      setFeedback({type: "error", text: errorMessage(err)});
    }
  };
  return <article className="product-card"><Link to={`/products/${product.id}`} className="product-image"><img src={product.image_url||"https://placehold.co/600x450?text=ShopSphere"} alt={product.name}/><span>{product.category_name}</span></Link><div className="product-body"><div className="rating"><Star size={15} fill="currentColor"/> {product.average_rating} <span>({product.review_count})</span></div><Link to={`/products/${product.id}`}><h3>{product.name}</h3></Link><div className="product-bottom"><strong>₹{Number(product.price).toLocaleString("en-IN")}</strong><div>{onRemoveWishlist?<button className="icon-button" onClick={removeWish} aria-label="Remove from wishlist"><Trash2 size={18}/></button>:<button className="icon-button" onClick={wish} aria-label="Add to wishlist"><Heart size={18}/></button>}<button className="icon-button dark" onClick={addCart} disabled={!product.in_stock} aria-label="Add to cart"><ShoppingCart size={18}/></button></div></div>{feedback&&<p className={feedback.type} role="status">{feedback.text}</p>}</div></article>;
}
