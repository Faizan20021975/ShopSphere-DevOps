import { Route, Routes } from "react-router-dom";
import Header from "./components/Header";
import Footer from "./components/Footer";
import ProtectedRoute from "./components/ProtectedRoute";
import AdminPage from "./pages/AdminPage";
import AuthPage from "./pages/AuthPage";
import CartPage from "./pages/CartPage";
import CheckoutPage from "./pages/CheckoutPage";
import HomePage from "./pages/HomePage";
import OrdersPage from "./pages/OrdersPage";
import ProductPage from "./pages/ProductPage";
import WishlistPage from "./pages/WishlistPage";

export default function App(){return <><Header/><main><Routes><Route path="/" element={<HomePage/>}/><Route path="/products/:id" element={<ProductPage/>}/><Route path="/login" element={<AuthPage/>}/><Route path="/cart" element={<ProtectedRoute><CartPage/></ProtectedRoute>}/><Route path="/checkout" element={<ProtectedRoute><CheckoutPage/></ProtectedRoute>}/><Route path="/orders" element={<ProtectedRoute><OrdersPage/></ProtectedRoute>}/><Route path="/wishlist" element={<ProtectedRoute><WishlistPage/></ProtectedRoute>}/><Route path="/admin" element={<ProtectedRoute admin><AdminPage/></ProtectedRoute>}/><Route path="*" element={<section className="empty"><h1>Page not found</h1></section>}/></Routes></main><Footer/></>}
