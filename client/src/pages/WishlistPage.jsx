import { useEffect, useState } from "react";
import api from "../api/client";
import ProductCard from "../components/ProductCard";
export default function WishlistPage(){const [items,setItems]=useState([]);useEffect(()=>{api.get("/wishlist/").then(({data})=>setItems(data));},[]);return <section className="container page"><div className="section-heading"><h1>Your wishlist</h1><p>{items.length} saved products</p></div>{items.length?<div className="product-grid">{items.map(item=><ProductCard key={item.id} product={item.product}/>)}</div>:<div className="empty">Your wishlist is empty.</div>}</section>}
