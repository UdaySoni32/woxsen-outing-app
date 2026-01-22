// src/components/ParentProfileSection.jsx
import React, { useState, useEffect } from 'react';
import SignaturePadComponent from './SignaturePad';

const ParentProfileSection = ({ token }) => {
  const consentText = "This signature confirms consent for outing requests generated for AY 2025–26 during weekends and declared holidays.";
  
  const [profile, setProfile] = useState({
    father_name: '',
    father_email: '',
    father_phone: '',
    mother_name: '',
    mother_email: '',
    mother_phone: '',
  });
  const [profileExists, setProfileExists] = useState(false);

  // Fetch existing profile when component loads
  useEffect(() => {
    if (token) {
      fetch('http://127.0.0.1:8000/parent_profile/me/', {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      .then(response => {
        if (response.ok) {
          return response.json();
        }
        return null;
      })
      .then(data => {
        if (data) {
          setProfile(data);
          setProfileExists(true);
        }
      });
    }
  }, [token]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setProfile(prev => ({ ...prev, [name]: value }));
  };

  const handleProfileSubmit = async (e) => {
    e.preventDefault();
    const url = profileExists 
      ? 'http://127.0.0.1:8000/parent_profile/me/' 
      : 'http://127.0.0.1:8000/parent_profile/';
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
      alert('Parent profile saved successfully!');
    } catch (error) {
      alert(error.message);
    }
  };

  const handleSaveSignature = (signatureBase64) => {
    if (!profileExists) {
      alert("Please create and save the parent profile before adding a signature.");
      return;
    }
    // ... (rest of the signature logic remains the same)
    if (!token) {
      alert("You are not logged in. Cannot save signature.");
      return;
    }

    const payload = {
      signature_base64: signatureBase64,
      consent_text: consentText
    };

    fetch('http://127.0.0.1:8000/parent_profile/signature', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`
      },
      body: JSON.stringify(payload)
    })
    .then(response => response.json())
    .then(data => {
      console.log('Signature saved successfully:', data);
      alert('Signature saved!');
    })
    .catch(error => {
      console.error('Error saving signature:', error);
      alert('Failed to save signature. Check console for details.');
    });
  };

  return (
    <div>
      <h2>Parent Profile & Signature</h2>
      <form onSubmit={handleProfileSubmit}>
        <h3>Parent Details</h3>
        {/* Simple form layout */}
        <input name="father_name" value={profile.father_name} onChange={handleInputChange} placeholder="Father's Name" required />
        <input name="father_email" value={profile.father_email} onChange={handleInputChange} placeholder="Father's Email" type="email" />
        <input name="father_phone" value={profile.father_phone} onChange={handleInputChange} placeholder="Father's Phone" required />
        <br />
        <input name="mother_name" value={profile.mother_name} onChange={handleInputChange} placeholder="Mother's Name" required />
        <input name="mother_email" value={profile.mother_email} onChange={handleInputChange} placeholder="Mother's Email" type="email" />
        <input name="mother_phone" value={profile.mother_phone} onChange={handleInputChange} placeholder="Mother's Phone" required />
        <br />
        <button type="submit">{profileExists ? 'Update Profile' : 'Create Profile'}</button>
      </form>
      <hr />
      <h3>Parent Consent and Signature</h3>
      <p>Please read the consent text below and provide a signature.</p>
      <blockquote>
        <p><em>{consentText}</em></p>
      </blockquote>
      <SignaturePadComponent handleSave={handleSaveSignature} />
    </div>
  );
};

export default ParentProfileSection;


