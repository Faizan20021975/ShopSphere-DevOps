import { useEffect, useState } from "react";
import api, { errorMessage } from "../api/client";
import ProductCard from "../components/ProductCard";
export default function WishlistPage(){
  const [items,setItems]=useState([]);
  const [error,setError]=useState("");
  useEffect(()=>{
    api.get("/wishlist/").then(({data})=>setItems(data)).catch(err=>setError(errorMessage(err)));
  },[]);
  const remove=async(productId)=>{
    setError("");
    await api.delete(`/wishlist/${productId}/`);
    setItems(current=>current.filter(item=>item.product.id!==productId));
  };
  return <section className="container page"><div className="section-heading"><h1>Your wishlist</h1><p>{items.length} saved products</p></div>{error&&<p className="error">{error}</p>}{items.length?<div className="product-grid">{items.map(item=><ProductCard key={item.id} product={item.product} onRemoveWishlist={remove}/>)}</div>:<div className="empty">Your wishlist is empty.</div>}</section>;
}
