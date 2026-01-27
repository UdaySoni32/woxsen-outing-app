// src/components/Login.jsx
import { useState } from 'react';
import Input from './ui/Input';
import Button from './ui/Button';

const Login = ({ handleLogin, goToForgotPassword, goToSignup }) => {
  const [email, setEmail] = useState('student@example.com'); // Default for easy testing
  const [password, setPassword] = useState('securepass'); // Default for easy testing

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!email || !password) {
      alert('Please enter both email and password.');
      return;
    }
    handleLogin(email, password);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <Input
        label="Email Address"
        id="email"
        type="email"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        required
      />
      <Input
        label="Password"
        id="password"
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />
      <div className="text-right text-sm">
        <button type="button" onClick={goToForgotPassword} className="text-primary hover:underline">
          Forgot Password?
        </button>
      </div>
      <Button type="submit" variant="primary" className="w-full">
        Login
      </Button>
      <div className="text-center mt-4">
        <button type="button" onClick={goToSignup} className="text-sm text-primary hover:underline">
          Don't have an account? Sign Up
        </button>
      </div>
    </form>
  );
};

export default Login;
