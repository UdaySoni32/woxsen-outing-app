// src/components/Auth/ForgotPassword.jsx
import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';

const ForgotPassword = ({ goToVerifyOtp, setTempEmail }) => {
  const [email, setEmail] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!email) {
      alert("Please enter your email address.");
      return;
    }

    try {
      const response = await fetch(`${import.meta.env.VITE_APP_API_URL}/password/forgot`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to send OTP');
      }
      alert(data.message);
      setTempEmail(email); // Store email for OTP verification
      goToVerifyOtp('reset'); // Go to OTP verification for password reset
    } catch (error) {
      alert(error.message);
    }
  };

  return (
    <div className="w-full max-w-md mx-auto p-4">
      <h2 className="text-xl font-semibold text-gray-800 border-b pb-2 mb-6 text-center">Forgot Password</h2>
      <p className="text-sm text-gray-600 mb-4 text-center">
        Enter your email address to receive a password reset OTP.
      </p>
      <form onSubmit={handleSubmit} className="space-y-6">
        <Input
          label="Email Address"
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
        <Button type="submit" variant="primary" className="w-full">
          Send OTP
        </Button>
      </form>
    </div>
  );
};

export default ForgotPassword;
