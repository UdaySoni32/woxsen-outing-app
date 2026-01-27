// src/components/Auth/ResetPassword.jsx
import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';

const ResetPassword = ({ tempEmail, goToLogin }) => {
  const [otp, setOtp] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!otp || !newPassword || !confirmPassword) {
      alert("Please fill in all fields.");
      return;
    }
    if (newPassword !== confirmPassword) {
      alert("New password and confirm password do not match.");
      return;
    }
    if (!tempEmail) {
        alert("No email found for password reset. Please go back and try again.");
        return;
    }

    try {
      const response = await fetch(`${import.meta.env.VITE_APP_API_URL}/password/reset`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            email: tempEmail,
            otp: otp,
            new_password: newPassword
        }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to reset password');
      }
      alert(data.message);
      goToLogin(); // Go to login screen
    } catch (error) {
      alert(error.message);
    }
  };

  return (
    <div className="w-full max-w-md mx-auto p-4">
      <h2 className="text-xl font-semibold text-gray-800 border-b pb-2 mb-6 text-center">Reset Password</h2>
      <p className="text-sm text-gray-600 mb-4 text-center">
        Enter the OTP sent to <span className="font-semibold">{tempEmail}</span> and your new password.
      </p>
      <form onSubmit={handleSubmit} className="space-y-6">
        <Input
          label="One-Time Password (OTP)"
          id="otp"
          type="text"
          value={otp}
          onChange={(e) => setOtp(e.target.value)}
          required
        />
        <Input
          label="New Password"
          id="newPassword"
          type="password"
          value={newPassword}
          onChange={(e) => setNewPassword(e.target.value)}
          required
        />
        <Input
          label="Confirm New Password"
          id="confirmPassword"
          type="password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
          required
        />
        <Button type="submit" variant="primary" className="w-full">
          Reset Password
        </Button>
      </form>
    </div>
  );
};

export default ResetPassword;
