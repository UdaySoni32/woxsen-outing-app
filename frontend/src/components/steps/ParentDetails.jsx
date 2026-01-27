// src/components/steps/ParentDetails.jsx
import { useState } from 'react';
import Input from '../ui/Input';
import Button from '../ui/Button';
import SignaturePadComponent from './SignaturePad.jsx';

const ParentDetails = ({ formData, updateFormData, nextStep, prevStep }) => {
  const [localData, setLocalData] = useState({
    fatherName: formData.fatherName || '',
    fatherEmail: formData.fatherEmail || '',
    fatherMobile: formData.fatherMobile || '',
    motherName: formData.motherName || '',
    motherEmail: formData.motherEmail || '',
    motherMobile: formData.motherMobile || '',
    parentSignature: formData.parentSignature || null,
  });
  const [showFather, setShowFather] = useState(true);
  const [showMother, setShowMother] = useState(true);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setLocalData(prev => ({ ...prev, [name]: value }));
  };
  
  const handleSignatureSave = (signature) => {
    setLocalData(prev => ({ ...prev, parentSignature: signature }));
    alert('Signature captured. Click "Next Step" to save.');
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!localData.parentSignature) {
      alert("A parent's signature is required to proceed.");
      return;
    }
    updateFormData(localData);
    nextStep();
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <h2 className="text-xl font-semibold text-gray-800 border-b pb-2 mb-6">Step 3: Parent / Guardian Details</h2>
      
      {/* Father Details Card */}
      <div className="border rounded-lg p-4 mb-6">
        <h3 className="font-semibold text-lg cursor-pointer" onClick={() => setShowFather(!showFather)}>
          Father's Details {showFather ? '(-)' : '(+)'}
        </h3>
        {showFather && (
          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-6 mb-4">
            <Input label="Name" id="fatherName" value={localData.fatherName} onChange={handleChange} required />
            <Input label="Email" id="fatherEmail" type="email" value={localData.fatherEmail} onChange={handleChange} />
            <Input label="Mobile Number" id="fatherMobile" type="tel" value={localData.fatherMobile} onChange={handleChange} required />
          </div>
        )}
      </div>

      {/* Mother Details Card */}
      <div className="border rounded-lg p-4">
        <h3 className="font-semibold text-lg cursor-pointer" onClick={() => setShowMother(!showMother)}>
          Mother's Details {showMother ? '(-)' : '(+)'}
        </h3>
        {showMother && (
          <div className="mt-4 grid grid-cols-1 md:grid-cols-2 gap-6">
            <Input label="Name" id="motherName" value={localData.motherName} onChange={handleChange} required />
            <Input label="Email" id="motherEmail" type="email" value={localData.motherEmail} onChange={handleChange} />
            <Input label="Mobile Number" id="motherMobile" type="tel" value={localData.motherMobile} onChange={handleChange} required />
          </div>
        )}
      </div>

      {/* Signature Section */}
      <div className="border rounded-lg p-4">
        <h3 className="font-semibold text-lg">Parent / Guardian Signature</h3>
        <p className="text-sm text-gray-600">Please provide a signature from one parent/guardian.</p>
        {localData.parentSignature ? (
          <div className="mt-4">
            <p className="text-green-600 font-semibold">✓ Signature Captured</p>
            <img src={localData.parentSignature} alt="Parent Signature" className="mt-2 border rounded" style={{maxWidth: '200px'}} />
            <Button type="button" variant="secondary" onClick={() => setLocalData(prev => ({...prev, parentSignature: null}))}>
              Clear & Re-sign
            </Button>
          </div>
        ) : (
          <div className="mt-4">
            <SignaturePadComponent handleSave={handleSignatureSave} />
            <p className="text-sm text-red-600 mt-2">Signature required to proceed.</p>
          </div>
        )}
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

export default ParentDetails;

