// src/components/Signup.jsx
import { useState } from 'react';
import Input from './ui/Input';
import Button from './ui/Button';

const Signup = ({ handleSignup, goToLogin }) => {
  const [email, setEmail] = useState('');
  const [studentId, setStudentId] = useState('');
  const [password, setPassword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!email || !studentId || !password) {
      alert('Please fill in all fields.');
      return;
    }
    handleSignup(email, studentId, password);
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
        label="Student ID"
        id="studentId"
        value={studentId}
        onChange={(e) => setStudentId(e.target.value)}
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
      <Button type="submit" variant="primary" className="w-full">
        Create Account
      </Button>
      <div className="text-center mt-4">
        <button type="button" onClick={goToLogin} className="text-sm text-primary hover:underline">
          Already have an account? Log In
        </button>
      </div>
    </form>
  );
};

export default Signup;
