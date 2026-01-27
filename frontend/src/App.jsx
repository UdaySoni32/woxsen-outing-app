// src/App.jsx
import { useState } from 'react';
import Header from './components/Header';
import Footer from './components/Footer';
import AuthSection from './components/AuthSection';
import StudentDetails from './components/steps/StudentDetails';
import OutingDetails from './components/steps/OutingDetails';
import ParentDetails from './components/steps/ParentDetails';
import PreviewAndPay from './components/steps/PreviewAndPay';
import OutingRequestSection from './components/OutingRequestSection.jsx'; // OutingRequestSection is in components, not steps

function App() {
  const [token, setToken] = useState(null);
  const [view, setView] = useState('student'); // Default view after login

  const isLoggedIn = !!token;

  const handleLogout = () => {
    setToken(null);
    setView('student'); // Reset view on logout
  };

  const renderMainContent = () => {
    if (!isLoggedIn) {
      return <AuthSection setToken={setToken} />;
    }

    switch (view) {
      case 'student':
        return <StudentDetails token={token} />;
      case 'parent':
        return <ParentDetails token={token} />;
      case 'outing':
        return <OutingRequestSection token={token} />;
      default:
        return <StudentDetails token={token} />;
    }
  };

  return (
    <div className="bg-gray-100 min-h-screen font-sans text-gray-800 flex items-center justify-center p-4">
      <div className="container mx-auto max-w-4xl w-full">
        <Header />
        
        {isLoggedIn && (
          <nav className="flex justify-center space-x-4 my-4">
            <Button onClick={() => setView('student')} variant={view === 'student' ? 'primary' : 'secondary'}>Student Details</Button>
            <Button onClick={() => setView('parent')} variant={view === 'parent' ? 'primary' : 'secondary'}>Parent Details</Button>
            <Button onClick={() => setView('outing')} variant={view === 'outing' ? 'primary' : 'secondary'}>Outing Requests</Button>
          </nav>
        )}

        <main className="bg-white rounded-lg shadow-xl p-6 sm:p-8">
          {renderMainContent()}
        </main>
        
        {isLoggedIn && (
          <div className="text-center mt-4">
            <button onClick={handleLogout} className="text-sm text-gray-500 hover:underline">Log Out</button>
          </div>
        )}

        <Footer />
      </div>
    </div>
  );
}

// Dummy Button component for App.jsx context, as ui/Button might not be accessible here directly
// This is a temporary measure to avoid another import hell.
const Button = ({ children, onClick, variant = 'primary' }) => {
  const baseClasses = "px-4 py-2 rounded-md font-semibold focus:outline-none focus:ring-2 focus:ring-offset-2 transition-all duration-300 ease-in-out";
  const variants = {
    primary: "bg-primary text-white hover:bg-primary-dark focus:ring-primary-light",
    secondary: "bg-gray-200 text-gray-800 hover:bg-gray-300 focus:ring-gray-400",
  };
  return (
    <button onClick={onClick} className={`${baseClasses} ${variants[variant]}`}>
      {children}
    </button>
  );
};


export default App;

