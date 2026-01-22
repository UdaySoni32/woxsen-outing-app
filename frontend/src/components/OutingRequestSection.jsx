// src/components/OutingRequestSection.jsx
import React, { useState, useEffect } from 'react';

const OutingRequestSection = ({ token }) => {
  const [outingRequests, setOutingRequests] = useState([]);
  const [formData, setFormData] = useState({
    purpose: '',
    out_datetime: '',
    return_datetime: '',
  });
  const [selectedRequest, setSelectedRequest] = useState(null);

  const fetchOutingRequests = async () => {
    if (!token) return;
    try {
      const response = await fetch('http://127.0.0.1:8000/outing_requests/me/', {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (!response.ok) {
        throw new Error('Failed to fetch outing requests');
      }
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
    if (!token) {
      alert("Please log in to create an outing request.");
      return;
    }

    try {
      const response = await fetch('http://127.0.0.1:8000/outing_requests/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.detail || 'Failed to create outing request');
      }
      alert('Outing request created successfully!');
      setFormData({ purpose: '', out_datetime: '', return_datetime: '' });
      fetchOutingRequests(); // Refresh the list
    } catch (error) {
      alert(error.message);
    }
  };

  const handleRequestSelect = async (requestId) => {
    if (!token) return;
    try {
      const response = await fetch(`http://127.0.0.1:8000/outing_requests/${requestId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (!response.ok) {
        throw new Error('Failed to fetch outing request details');
      }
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
        <div>
          <label>Purpose:</label>
          <input
            type="text"
            name="purpose"
            value={formData.purpose}
            onChange={handleInputChange}
            required
          />
        </div>
        <div>
          <label>Out Date & Time:</label>
          <input
            type="datetime-local"
            name="out_datetime"
            value={formData.out_datetime}
            onChange={handleInputChange}
            required
          />
        </div>
        <div>
          <label>Return Date & Time:</label>
          <input
            type="datetime-local"
            name="return_datetime"
            value={formData.return_datetime}
            onChange={handleInputChange}
            required
          />
        </div>
        <button type="submit">Submit Request</button>
      </form>

      <h3>My Requests</h3>
      <ul>
        {outingRequests.length === 0 ? (
          <li>No outing requests yet.</li>
        ) : (
          outingRequests.map(req => (
            <li key={req.id}>
              {req.purpose} - {new Date(req.out_datetime).toLocaleString()} to {new Date(req.return_datetime).toLocaleString()} (Status: {req.status})
              <button onClick={() => handleRequestSelect(req.id)}>View Details</button>
            </li>
          ))
        )}
      </ul>

      {selectedRequest && (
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
                    src={`http://127.0.0.1:8000/${selectedRequest.parent_profile.signature_png_path}`} 
                    alt="Parent Signature" 
                    style={{ maxWidth: '200px', border: '1px solid #ccc' }} 
                  />
                </>
              )}
            </>
          )}
        </div>
      )}
    </div>
  );
};

export default OutingRequestSection;
