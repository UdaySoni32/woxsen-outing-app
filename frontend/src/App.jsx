import React, { useState } from 'react';
import './App.css';
import AuthSection from './components/AuthSection';
import StudentProfileSection from './components/StudentProfileSection';
import ParentProfileSection from './components/ParentProfileSection';
import OutingRequestSection from './components/OutingRequestSection';

function App() {
  const [view, setView] = useState('auth'); // 'auth', 'student', 'parent'
  const [token, setToken] = useState(null);

  const isLoggedIn = !!token;

  const handleLogout = () => {
    setToken(null);
    setView('auth');
  };

  const renderView = () => {
    if (!isLoggedIn) {
      // If not logged in, force the auth view
      return <AuthSection setToken={setToken} setView={setView} />;
    }

    switch (view) {
      case 'student':
        return <StudentProfileSection token={token} />;
      case 'parent':
        return <ParentProfileSection token={token} />;
      case 'outing':
        return <OutingRequestSection token={token} />;
      case 'auth':
      default:
        // This case should not be reachable if logged in, but as a fallback:
        return <StudentProfileSection token={token} />;
    }
  };

  return (
    <div className="App">
      <header>
        <h1>Outing Form Application</h1>
        <nav>
          {isLoggedIn ? (
            <>
              <button onClick={() => setView('student')}>Student Profile</button>
              <button onClick={() => setView('parent')}>Parent Profile & Signature</button>
              <button onClick={() => setView('outing')}>Outing Requests</button>
              <button onClick={handleLogout}>Log Out</button>
            </>
          ) : (
            <p>Please log in to continue.</p>
          )}
        </nav>
      </header>
      <main>
        {renderView()}
      </main>
    </div>
  );
}

export default App;


