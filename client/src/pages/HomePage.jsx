
import { ArrowRight, ShieldCheck, Truck } from "lucide-react";
import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import api from "../api/client";
import ProductCard from "../components/ProductCard";

export default function HomePage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [filters, setFilters] = useState({
    search: "",
    category: searchParams.get("category") || "",
    ordering: "-created_at",
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const category = searchParams.get("category") || "";
    setFilters((current) =>
      current.category === category ? current : { ...current, category }
    );
  }, [searchParams]);

  useEffect(() => {
    api.get("/categories/").then(({ data }) => setCategories(data));
  }, []);

  useEffect(() => {
    setLoading(true);
    api
      .get("/products/", { params: filters })
      .then(({ data }) => setProducts(data.results || data))
      .finally(() => setLoading(false));
  }, [filters]);

  const categoryName =
    categories.find((category) => category.slug === filters.category)?.name ||
    (filters.category
      ? filters.category.charAt(0).toUpperCase() + filters.category.slice(1)
      : "");

  const updateCategory = (category) => {
    setFilters((current) => ({ ...current, category }));

    setSearchParams((params) => {
      const nextParams = new URLSearchParams(params);

      if (category) nextParams.set("category", category);
      else nextParams.delete("category");

      return nextParams;
    });
  };

  return (
    <>
      <section className="hero">
        <div className="container hero-grid">
          <div>
            <span className="eyebrow">CURATED FOR EVERYDAY LIFE</span>

            <h1>
              Trending products.
              <br />
              <em>Smarter shopping.</em>
            </h1>

            <p>
              Discover quality essentials with transparent pricing, secure
              checkout and order tracking from purchase to delivery.
            </p>

            <a className="button" href="#catalog">
              Explore collection <ArrowRight size={18} />
            </a>
          </div>

          <div className="hero-card">
            <span>New collection</span>
            <h2>Designed for your everyday</h2>
            <p>Thoughtful products. Fair prices. Delivered safely.</p>
          </div>
        </div>
      </section>

      <section className="benefits">
        <div className="container benefits-grid">
          <div>
            <Truck />
            <span>
              <b>Fast delivery</b>
              <small>Tracked at every step</small>
            </span>
          </div>

          <div>
            <ShieldCheck />
            <span>
              <b>Secure checkout</b>
              <small>Your data stays protected</small>
            </span>
          </div>

          <div>
            <ArrowRight />
            <span>
              <b>Simple returns</b>
              <small>Support when you need it</small>
            </span>
          </div>
        </div>
      </section>

      <section id="catalog" className="container catalog">
        <div className="section-heading">
          <div>
            <span className="eyebrow">THE COLLECTION</span>
            <h2>{categoryName || "Shop all products"}</h2>
          </div>

          <p>{products.length} products found</p>
        </div>

        <div className="filters">
          <input
            placeholder="Search products..."
            value={filters.search}
            onChange={(e) =>
              setFilters({ ...filters, search: e.target.value })
            }
          />

          <select
            value={filters.category}
            onChange={(e) => updateCategory(e.target.value)}
          >
            <option value="">All categories</option>

            {filters.category &&
              !categories.some(
                (category) => category.slug === filters.category
              ) && (
                <option value={filters.category}>{categoryName}</option>
              )}

            {categories.map((c) => (
              <option value={c.slug} key={c.id}>
                {c.name}
              </option>
            ))}
          </select>

          <select
            value={filters.ordering}
            onChange={(e) =>
              setFilters({ ...filters, ordering: e.target.value })
            }
          >
            <option value="-created_at">Newest</option>
            <option value="price">Price: low to high</option>
            <option value="-price">Price: high to low</option>
            <option value="name">Name</option>
          </select>
        </div>

        {loading ? (
          <div className="empty">Loading products...</div>
        ) : products.length ? (
          <div className="product-grid">
            {products.map((p) => (
              <ProductCard product={p} key={p.id} />
            ))}
          </div>
        ) : (
          <div className="empty">
            <h2>No products found</h2>
            <p>Try another category or browse the full collection.</p>
            <button
              className="button secondary"
              onClick={() => updateCategory("")}
            >
              Shop all products
            </button>
          </div>
        )}
      </section>
    </>
  );
}
