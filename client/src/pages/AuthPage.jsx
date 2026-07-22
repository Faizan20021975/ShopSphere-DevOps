import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { errorMessage } from "../api/client";
import { useAuth } from "../context/AuthContext";

export default function AuthPage(){
  const [mode,setMode]=useState("login"),[form,setForm]=useState({username:"",email:"",password:"",first_name:"",last_name:""}),[error,setError]=useState("");
  const {login,register}=useAuth(),navigate=useNavigate(),location=useLocation();
  const submit=async e=>{e.preventDefault();setError("");try{if(mode==="register"){await register(form);await login({username:form.username,password:form.password});}else await login({username:form.username,password:form.password});navigate(location.state?.from?.pathname||"/");}catch(err){setError(errorMessage(err));}};
  return <section className="auth-wrap"><div className="auth-panel"><span className="eyebrow">WELCOME TO SHOPSPHERE</span><h1>{mode==="login"?"Sign in to continue":"Create your account"}</h1><p>Manage your cart, saved products and every order in one place.</p><form onSubmit={submit}>{mode==="register"&&<div className="form-row"><input placeholder="First name" onChange={e=>setForm({...form,first_name:e.target.value})}/><input placeholder="Last name" onChange={e=>setForm({...form,last_name:e.target.value})}/></div>}<label>Username<input required value={form.username} onChange={e=>setForm({...form,username:e.target.value})}/></label>{mode==="register"&&<label>Email<input required type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/></label>}<label>Password<input required minLength="8" type="password" value={form.password} onChange={e=>setForm({...form,password:e.target.value})}/></label>{error&&<p className="error">{error}</p>}<button className="button full">{mode==="login"?"Sign in":"Create account"}</button></form><button className="text-button" onClick={()=>setMode(mode==="login"?"register":"login")}>{mode==="login"?"New here? Create an account":"Already registered? Sign in"}</button></div></section>;
}
