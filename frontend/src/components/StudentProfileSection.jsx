// src/components/StudentProfileSection.jsx
import React, { useState, useEffect } from 'react';

const StudentProfileSection = ({ token }) => {
  const [profile, setProfile] = useState({
    name: '',
    program: '',
    batch: '',
    section: '',
    mobile: '',
  });
  const [profileExists, setProfileExists] = useState(false);

  // Fetch existing profile when component loads
  useEffect(() => {
    if (token) {
      fetch('http://127.0.0.1:8000/student_profile/me/', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      .then(response => {
        if (response.ok) {
          return response.json();
        }
        return null; // Profile not found (404)
      })
      .then(data => {
        if (data) {
          setProfile(data);
          setProfileExists(true);
        }
      })
      .catch(error => console.error("Error fetching student profile:", error));
    }
  }, [token]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setProfile(prev => ({ ...prev, [name]: value }));
  };

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    const url = profileExists 
      ? 'http://127.0.0.1:8000/student_profile/me/' 
      : 'http://127.0.0.1:8000/student_profile/';
    const method = profileExists ? 'PUT' : 'POST';

    try {
      const response = await fetch(url, {
        method: method,
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(profile)
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to save profile');
      }
      setProfile(data);
      setProfileExists(true);
      alert('Student profile saved successfully!');
    } catch (error) {
      alert(error.message);
    }
  };

  return (
    <div>
      <h2>Student Profile</h2>
      <form onSubmit={handleProfileSubmit}>
        <h3>Your Details</h3>
        <input name="name" value={profile.name} onChange={handleInputChange} placeholder="Full Name" required />
        <input name="program" value={profile.program} onChange={handleInputChange} placeholder="Program" required />
        <input name="batch" value={profile.batch} onChange={handleInputChange} placeholder="Batch" required />
        <input name="section" value={profile.section} onChange={handleInputChange} placeholder="Section" required />
        <input name="mobile" value={profile.mobile} onChange={handleInputChange} placeholder="Mobile Number" required />
        <br />
        <button type="submit">{profileExists ? 'Update Profile' : 'Create Profile'}</button>
      </form>
    </div>
  );
};

export default StudentProfileSection;