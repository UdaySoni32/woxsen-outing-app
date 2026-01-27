// src/components/OutingRequestSection.jsx
import React, { useState, useEffect } from 'react';
import Button from './ui/Button';
import Input from './ui/Input';

const OutingRequestSection = ({ token }) => {
  const [outingRequests, setOutingRequests] = useState([]);
  const [formData, setFormData] = useState({
    purpose: '',
    out_datetime: '',
    return_datetime: '',
  });
  const [selectedRequest, setSelectedRequest] = useState(null);
  const [userData, setUserData] = useState(null);

  const API_BASE_URL = import.meta.env.VITE_APP_API_API_URL;

  // Fetch user data for pre-filling Razorpay checkout
  useEffect(() => {
    if (token) {
      fetch(`${API_BASE_URL}/users/me/`, {
        headers: { 'Authorization': `Bearer ${token}` }
      })
      .then(res => res.json())
      .then(data => setUserData(data))
      .catch(() => setUserData(null));
    }
  }, [token]);

  const fetchOutingRequests = async () => {
    if (!token) return;
    try {
      const response = await fetch(`${API_BASE_URL}/outing_requests/me/`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (!response.ok) throw new Error('Failed to fetch outing requests');
      const data = await response.json();
      setOutingRequests(data);
    } catch (error) {
      console.error('Error fetching outing requests:', error);
    }
  };

  useEffect(() => {
    fetchOutingRequests();
  }, [token]);

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!token) return;
    try {
      const response = await fetch(`${API_BASE_URL}/outing_requests/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Failed to create outing request');
      alert('Outing request created successfully!');
      setFormData({ purpose: '', out_datetime: '', return_datetime: '' });
      fetchOutingRequests(); // Refresh list
    } catch (error) {
      alert(error.message);
    }
  };

  const handleInitiatePayment = async (requestId) => {
    if (!token || !userData) {
      alert("User data not loaded. Please wait a moment and try again.");
      return;
    }
    
    try {
      // 1. Get Order ID from our backend
      const response = await fetch(`${API_BASE_URL}/outing_requests/${requestId}/initiate-payment`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Failed to initiate payment');

      // 2. Open Razorpay Checkout
      const options = {
        key: data.razorpay_key_id,
        amount: data.amount,
        currency: "INR",
        name: "Woxsen Outing Form",
        description: `Fee for Outing Request #${requestId}`,
        order_id: data.razorpay_order_id,
        handler: function (response) {
          // This function is called on successful payment
          alert(`Payment successful! Payment ID: ${response.razorpay_payment_id}`);
          // The backend webhook will handle the rest. We just refresh the UI after a delay.
          setTimeout(() => {
            fetchOutingRequests();
            handleRequestSelect(requestId);
          }, 2000); // 2-second delay to allow webhook to process
        },
        prefill: {
          name: userData.student_profile?.name || "Student Name",
          email: userData.email,
          contact: userData.student_profile?.mobile || ""
        },
        notes: {
          address: "Woxsen University"
        },
        theme: {
          color: "#0D2444" // Your primary color
        }
      };
      const rzp = new window.Razorpay(options);
      rzp.open();
    } catch (error) {
      alert(error.message);
    }
  };

  const handleRequestSelect = async (requestId) => {
    // ... (logic remains the same)
    if (!token) return;
    try {
        const response = await fetch(`${API_BASE_URL}/outing_requests/${requestId}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (!response.ok) throw new Error('Failed to fetch outing request details');
        const data = await response.json();
        setSelectedRequest(data);
    } catch (error) {
        console.error('Error fetching selected request:', error);
    }
  };


  return (
    <div>
      <h2>Outing Request Engine</h2>

      <h3>Create New Request</h3>
      <form onSubmit={handleSubmit}>
        <Input label="Purpose" name="purpose" value={formData.purpose} onChange={handleInputChange} required />
        <Input label="Out Date & Time" name="out_datetime" type="datetime-local" value={formData.out_datetime} onChange={handleInputChange} required />
        <Input label="Return Date & Time" name="return_datetime" type="datetime-local" value={formData.return_datetime} onChange={handleInputChange} required />
        <Button type="submit">Submit Request</Button>
      </form>

      <h3>My Requests</h3>
      <ul>
        {outingRequests.map(req => (
          <li key={req.id}>
            {req.purpose} - (Status: {req.status})
            <Button onClick={() => handleRequestSelect(req.id)} variant="secondary">View</Button>
            
            {req.status === 'pending' && (
              <Button onClick={() => handleInitiatePayment(req.id)} variant="accent">Pay & Generate PDF</Button>
            )}

            {(req.status === 'paid' || req.status === 'generated') && req.unique_pdf_id && (
                <a href={`${API_BASE_URL}/pdfs/${req.unique_pdf_id}`} target="_blank" rel="noopener noreferrer">
                    <Button variant="primary">Download PDF</Button>
                </a>
            )}
          </li>
        ))}
      </ul>

      {selectedRequest && (
        <div>
        <div style={{ border: '1px solid #ccc', padding: '15px', marginTop: '20px' }}>
          <h3>Outing Request Preview (ID: {selectedRequest.id})</h3>
          <h4>Request Details:</h4>
          <p><strong>Purpose:</strong> {selectedRequest.purpose}</p>
          <p><strong>Out:</strong> {new Date(selectedRequest.out_datetime).toLocaleString()}</p>
          <p><strong>Return:</strong> {new Date(selectedRequest.return_datetime).toLocaleString()}</p>
          <p><strong>Status:</strong> {selectedRequest.status}</p>
          <p><strong>Requested On:</strong> {new Date(selectedRequest.request_timestamp).toLocaleString()}</p>

          {selectedRequest.student_profile && (
            <>
              <h4>Student Details:</h4>
              <p><strong>Name:</strong> {selectedRequest.student_profile.name}</p>
              <p><strong>Student ID:</strong> {selectedRequest.student_profile.student_id}</p>
              <p><strong>Program:</strong> {selectedRequest.student_profile.program}</p>
              <p><strong>Batch:</strong> {selectedRequest.student_profile.batch}</p>
              <p><strong>Section:</strong> {selectedRequest.student_profile.section}</p>
              <p><strong>Mobile:</strong> {selectedRequest.student_profile.mobile}</p>
            </>
          )}

          {selectedRequest.parent_profile && (
            <>
              <h4>Parent Details:</h4>
              <p><strong>Father:</strong> {selectedRequest.parent_profile.father_name} ({selectedRequest.parent_profile.father_email}, {selectedRequest.parent_profile.father_phone})</p>
              <p><strong>Mother:</strong> {selectedRequest.parent_profile.mother_name} ({selectedRequest.parent_profile.mother_email}, {selectedRequest.parent_profile.mother_phone})</p>
              {selectedRequest.parent_profile.signature_png_path && (
                <>
                  <p><strong>Consent Text:</strong> {selectedRequest.parent_profile.consent_text}</p>
                  <p><strong>Signature Hash:</strong> {selectedRequest.parent_profile.signature_hash}</p>
                  <img 
                    src={`${API_BASE_URL}/${selectedRequest.parent_profile.signature_png_path.replace(/\\/g, '/')}`} 
                    alt="Parent Signature" 
                    style={{ maxWidth: '200px', border: '1px solid #ccc' }} 
                  />
                </>
              )}
            </>
          )}
        </div>
        </div>
      )}
    </div>
  );
};

export default OutingRequestSection;