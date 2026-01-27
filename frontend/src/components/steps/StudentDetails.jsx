// src/components/steps/StudentDetails.jsx
import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';

const StudentDetails = ({ formData, updateFormData, nextStep }) => {
  const [localData, setLocalData] = useState({
    studentName: formData.studentName || '',
    studentId: formData.studentId || '',
    program: formData.program || '',
    batchSection: formData.batchSection || '',
    studentEmail: formData.studentEmail || '',
    studentMobile: formData.studentMobile || '',
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setLocalData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    updateFormData(localData);
    nextStep();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <h2 className="text-xl font-semibold text-gray-800 border-b pb-2 mb-6">Step 1: Student Details</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-4">
        <Input
          label="Student Name"
          id="studentName"
          value={localData.studentName}
          onChange={handleChange}
          required
        />
        <Input
          label="Student ID"
          id="studentId"
          value={localData.studentId}
          onChange={handleChange}
          required
        />
        <Input
          label="Program"
          id="program"
          value={localData.program}
          onChange={handleChange}
          required
        />
        <Input
          label="Batch / Section"
          id="batchSection"
          value={localData.batchSection}
          onChange={handleChange}
          placeholder="e.g., B.Tech 2025 / Section A"
          required
        />
        <Input
          label="Student Email"
          id="studentEmail"
          type="email"
          value={localData.studentEmail}
          onChange={handleChange}
          required
        />
        <Input
          label="Student Mobile Number"
          id="studentMobile"
          type="tel"
          value={localData.studentMobile}
          onChange={handleChange}
          required
        />
      </div>
      <div className="flex justify-end pt-4">
        <Button type="submit" variant="accent">
          Next Step
        </Button>
      </div>
    </form>
  );
};

export default StudentDetails;

