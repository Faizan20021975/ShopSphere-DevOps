import { Minus, Plus, ShoppingBag, Star } from "lucide-react";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api, { errorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import { formatCurrency } from "../utils/currency";

export default function ProductPage(){
  const {id}=useParams(),navigate=useNavigate(),{user}=useAuth(),{add}=useCart(),[product,setProduct]=useState(null),[quantity,setQuantity]=useState(1),[review,setReview]=useState({rating:5,comment:""}),[message,setMessage]=useState("");
  const load=()=>api.get(`/products/${id}/`).then(({data})=>setProduct(data)); useEffect(()=>{load();},[id]);
  if(!product)return <div className="empty">Loading product...</div>;
  const addCart=async()=>{if(!user)return navigate("/login");try{await add(product.id,quantity);setMessage("Added to your cart.");}catch(e){setMessage(errorMessage(e));}};
  const submitReview=async e=>{e.preventDefault();if(!user)return navigate("/login");try{await api.post(`/products/${id}/reviews/`,review);setReview({rating:5,comment:""});load();}catch(e){setMessage(errorMessage(e));}};
  return <section className="container product-detail"><div className="detail-grid"><div className="detail-image"><img src={product.image_url} alt={product.name}/></div><div><span className="eyebrow">{product.category_name}</span><h1>{product.name}</h1><div className="rating"><Star size={17} fill="currentColor"/> {product.average_rating} · {product.review_count} reviews</div><p className="price">{formatCurrency(product.price)}</p><p className="description">{product.description}</p><p className={product.in_stock?"stock":"stock out"}>{product.in_stock?`${product.stock} available in stock`:"Out of stock"}</p><div className="buy-row"><div className="quantity"><button onClick={()=>setQuantity(Math.max(1,quantity-1))}><Minus/></button><b>{quantity}</b><button onClick={()=>setQuantity(Math.min(product.stock,quantity+1))}><Plus/></button></div><button className="button" disabled={!product.in_stock} onClick={addCart}><ShoppingBag size={18}/> Add to cart</button></div>{message&&<p className="notice">{message}</p>}</div></div><div className="reviews"><h2>Customer reviews</h2>{product.reviews?.map(r=><article key={r.id}><b>{r.user_name} · {r.rating}/5</b><p>{r.comment}</p></article>)}<form className="review-form" onSubmit={submitReview}><h3>Write a review</h3><select value={review.rating} onChange={e=>setReview({...review,rating:Number(e.target.value)})}>{[5,4,3,2,1].map(n=><option key={n} value={n}>{n} stars</option>)}</select><textarea placeholder="Share your experience" value={review.comment} onChange={e=>setReview({...review,comment:e.target.value})}/><button className="button small">Submit review</button></form></div></section>;
}
