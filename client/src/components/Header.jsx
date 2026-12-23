import { Heart, LogOut, Package, ShoppingBag, ShoppingCart, UserRound } from "lucide-react";
import { Link, NavLink } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

const categories = [
  {label: "Shirts", slug: "shirts"},
  {label: "Jeans", slug: "jeans"},
  {label: "Pants", slug: "pants"},
  {label: "Shoes", slug: "shoes"},
  {label: "Jackets", slug: "jackets"},
  {label: "Accessories", slug: "accessories"},
];

export default function Header() {
  const {user, logout, isAdmin} = useAuth();
  const {count} = useCart();
  return (
    <header className="header">
      <div className="container nav">
        <Link className="brand" to="/">
          <span><ShoppingBag size={22}/></span>
          S&F Apparel
        </Link>
        <nav className="primary-nav" aria-label="Main navigation">
          <NavLink to="/" end>Shop</NavLink>
          {user&&<NavLink to="/wishlist"><Heart size={17}/> Wishlist</NavLink>}
          {user&&<NavLink to="/orders"><Package size={17}/> Orders</NavLink>}
          {isAdmin&&<NavLink to="/admin">Admin</NavLink>}
        </nav>
        <div className="nav-actions">
          <Link className="cart-link" to="/cart" aria-label={`Shopping cart, ${count} items`}>
            <ShoppingCart/>
            <b>{count}</b>
          </Link>
          {user
            ? <><span className="user-pill"><UserRound size={16}/>{user.first_name||user.username}</span><button className="icon-button" onClick={logout} aria-label="Log out"><LogOut size={18}/></button></>
            : <Link className="button small" to="/login">Sign in</Link>}
        </div>
      </div>
      <nav className="category-nav" aria-label="Shop by category">
        <div className="container category-nav-list">
          <Link className="category-nav-all" to="/#catalog">Shop all</Link>
          {categories.map(category => (
            <Link key={category.slug} to={`/?category=${category.slug}#catalog`}>
              {category.label}
            </Link>
          ))}
        </div>
      </nav>
    </header>
  );
}
