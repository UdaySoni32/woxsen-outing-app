// src/components/steps/OutingDetails.jsx
import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';

const OutingDetails = ({ formData, updateFormData, nextStep, prevStep }) => {
  const [localData, setLocalData] = useState({
    outingPurpose: formData.outingPurpose || '',
    leavingTime: formData.leavingTime || '',
    returnTime: formData.returnTime || '',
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
      <h2 className="text-xl font-semibold text-gray-800 border-b pb-2 mb-6">Step 2: Outing Details</h2>
      <div className="grid grid-cols-1 gap-6 mb-4">
        <Input
          label="Purpose of Outing"
          id="outingPurpose"
          value={localData.outingPurpose}
          onChange={handleChange}
          required
        />
        <Input
          label="Leaving Date & Time"
          id="leavingTime"
          type="datetime-local"
          value={localData.leavingTime}
          onChange={handleChange}
          required
        />
        <Input
          label="Return Date & Time"
          id="returnTime"
          type="datetime-local"
          value={localData.returnTime}
          onChange={handleChange}
          required
        />
      </div>
      <div className="flex justify-between pt-4">
        <Button type="button" variant="secondary" onClick={prevStep}>
          Previous
        </Button>
        <Button type="submit" variant="accent">
          Next Step
        </Button>
      </div>
    </form>
  );
};

export default OutingDetails;

