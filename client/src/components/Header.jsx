import { Heart, LogOut, Package, ShoppingBag, ShoppingCart, UserRound } from "lucide-react";
import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Header() {
  const {user, logout, isAdmin} = useAuth();
  const {count} = useCart();
  return <header className="header"><div className="container nav"><Link className="brand" to="/"><span><ShoppingBag size={22}/></span>ShopSphere</Link><nav><NavLink to="/">Shop</NavLink>{user&&<NavLink to="/wishlist"><Heart size={17}/> Wishlist</NavLink>}{user&&<NavLink to="/orders"><Package size={17}/> Orders</NavLink>}{isAdmin&&<NavLink to="/admin">Admin</NavLink>}</nav><div className="nav-actions"><Link className="cart-link" to="/cart"><ShoppingCart/><b>{count}</b></Link>{user?<><span className="user-pill"><UserRound size={16}/>{user.first_name||user.username}</span><button className="icon-button" onClick={logout} aria-label="Log out"><LogOut size={18}/></button></>:<Link className="button small" to="/login">Sign in</Link>}</div></div></header>;
}
