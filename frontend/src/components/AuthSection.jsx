// src/components/AuthSection.jsx
import { useState } from 'react';
import Login from './Login';
import Signup from './Signup';
import ForgotPassword from './Auth/ForgotPassword';
import VerifyOtp from './Auth/VerifyOtp';
import ResetPassword from './Auth/ResetPassword';

const AuthSection = ({ setToken }) => {
  const [authView, setAuthView] = useState('login'); // 'login', 'signup', 'verifyOtp', 'forgotPassword', 'resetPassword'
  const [tempEmail, setTempEmail] = useState(''); // Email for OTP verification/reset
  const [signupDetails, setSignupDetails] = useState(null); // Full signup data for verification

  const goToLogin = () => { setAuthView('login'); setTempEmail(''); setSignupDetails(null); };
  const goToSignup = () => { setAuthView('signup'); setTempEmail(''); setSignupDetails(null); };
  const goToVerifyOtp = (type, email = null, details = null) => {
      setTempEmail(email || tempEmail);
      setSignupDetails(details || signupDetails);
      setAuthView('verifyOtp');
  };
  const goToForgotPassword = () => { setAuthView('forgotPassword'); };
  const goToResetPassword = () => { setAuthView('resetPassword'); };


  const handleInitiateSignup = async (email, studentId, password) => {
    try {
      const payload = { email, student_id: studentId, password };
      const response = await fetch(`${import.meta.env.VITE_APP_API_URL}/users/initiate-signup`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || data.message || 'Signup initiation failed');
      }
      
      alert(data.message);
      setSignupDetails(payload); // Store full signup details
      goToVerifyOtp('signup', email, payload); // Go to OTP verification for signup
    } catch (error) {
      alert(error.message);
    }
  };

  const handleLogin = async (email, password) => {
    const params = new URLSearchParams();
    params.append('username', email);
    params.append('password', password);

    try {
      const response = await fetch(`${import.meta.env.VITE_APP_API_URL}/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: params,
      });

      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Login failed');
      }

      setToken(data.access_token); // Update token in App.jsx
    } catch (error) {
      alert(error.message);
    }
  };

  const renderAuthView = () => {
    switch (authView) {
      case 'login':
        return <Login handleLogin={handleLogin} goToForgotPassword={goToForgotPassword} goToSignup={goToSignup} />;
      case 'signup':
        return <Signup handleSignup={handleInitiateSignup} goToLogin={goToLogin} />;
      case 'forgotPassword':
        return <ForgotPassword goToVerifyOtp={goToVerifyOtp} setTempEmail={setTempEmail} />;
      case 'verifyOtp':
        return <VerifyOtp 
                    tempEmail={tempEmail} 
                    verificationType={signupDetails ? 'signup' : 'reset'} 
                    goToResetPassword={goToResetPassword} 
                    goToLogin={goToLogin} 
                    setTempEmail={setTempEmail} 
                    signupDetails={signupDetails}
                />;
      case 'resetPassword':
        return <ResetPassword tempEmail={tempEmail} goToLogin={goToLogin} />;
      default:
        return <Login handleLogin={handleLogin} goToForgotPassword={goToForgotPassword} goToSignup={goToSignup} />;
    }
  };

  return (
    <div className="w-full max-w-md mx-auto p-4">
      {renderAuthView()}
    </div>
  );
};

export default AuthSection;