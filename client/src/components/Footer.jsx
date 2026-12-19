import { PackageCheck, ShieldCheck, ShoppingBag } from "lucide-react";
import { Link } from "react-router-dom";

const categories = [
  {label: "Shirts", slug: "shirts"},
  {label: "Jeans", slug: "jeans"},
  {label: "Pants", slug: "pants"},
  {label: "Shoes", slug: "shoes"},
  {label: "Jackets", slug: "jackets"},
  {label: "Accessories", slug: "accessories"},
];

export default function Footer() {
  return (
    <footer className="site-footer">
      <div className="container footer-grid">
        <div className="footer-brand">
          <Link className="brand footer-logo" to="/">
            <span><ShoppingBag size={21}/></span>
            S&F Apparel
          </Link>
          <p>Everyday style, thoughtfully chosen. Find your next favourite and enjoy a simple, secure way to shop.</p>
          <div className="footer-assurances">
            <span><ShieldCheck size={17}/> Secure checkout</span>
            <span><PackageCheck size={17}/> Track your orders</span>
          </div>
        </div>
        <div className="footer-column">
          <h2>Shop</h2>
          <Link to="/#catalog">All products</Link>
          {categories.map(category => (
            <Link key={category.slug} to={`/?category=${category.slug}#catalog`}>
              {category.label}
            </Link>
          ))}
        </div>
        <div className="footer-column">
          <h2>Your account</h2>
          <Link to="/login">Sign in</Link>
          <Link to="/cart">Shopping cart</Link>
          <Link to="/wishlist">Wishlist</Link>
          <Link to="/orders">Order history</Link>
        </div>
        <div className="footer-column footer-note">
          <h2>Shopping made simple</h2>
          <p>Browse the collection, check out securely, and follow your order from your account.</p>
        </div>
      </div>
      <div className="container footer-bottom">
        <span>© {new Date().getFullYear()} S&F Apparel. All rights reserved.</span>
        <span>Made for everyday shopping.</span>
      </div>
    </footer>
  );
}