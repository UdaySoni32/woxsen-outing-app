// src/components/AuthSection.jsx
import React, { useState } from 'react';
import Login from './Login';
import Signup from './Signup';

const AuthSection = ({ setToken, setView }) => {
  const [isLoginView, setIsLoginView] = useState(true);

  const handleLogin = async (email, password) => {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);

    try {
      const response = await fetch('http://127.0.0.1:8000/token', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: params,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Login failed');
      }

      setToken(data.access_token);
      setView('student'); // Switch view to student profile on successful login
    } catch (error) {
      alert(error.message);
    }
  };

  const handleSignup = async (email, studentId, password) => {
    try {
      const response = await fetch('http://127.0.0.1:8000/users/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, student_id: studentId, password }),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Signup failed');
      }
      
      alert('Signup successful! Please log in.');
      setIsLoginView(true); // Switch to login view after successful signup
    } catch (error) {
      alert(error.message);
    }
  };

  return (
    <div>
      <nav>
        <button onClick={() => setIsLoginView(true)} disabled={isLoginView}>Login</button>
        <button onClick={() => setIsLoginView(false)} disabled={!isLoginView}>Sign Up</button>
      </nav>
      <main>
        {isLoginView ? <Login handleLogin={handleLogin} /> : <Signup handleSignup={handleSignup} />}
      </main>
    </div>
  );
};

export default AuthSection;

